from decimal import Decimal, InvalidOperation
from statistics import median
from uuid import uuid4
from django.conf import settings
from django.core import signing
from django.core.paginator import Paginator
from django.db import IntegrityError
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Min, Sum, Count, Q, Prefetch
from django.http import HttpResponse, HttpResponseForbidden, JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from . import gateway
from .models import Event, Line, Order, Product, Profile, Review, Stock, Store
from .services import role, checkout, transition, review, audit, credit, price_basket


def home(request):
    return (
        redirect("dashboard")
        if request.user.is_authenticated
        else render(request, "home.html")
    )


def health(request):
    Store.objects.exists()
    return JsonResponse({"status": "ok"})


def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = UserCreationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        r = request.POST.get("role", "customer")
        if r not in ("customer", "vendor", "delivery"):
            return HttpResponseForbidden()
        try:
            with transaction.atomic():
                user = form.save()
                Profile.objects.create(user=user, role=r)
                if r == "vendor":
                    name = request.POST.get("store", "").strip()
                    cat = request.POST.get("category")
                    if (
                        not name
                        or len(name) > 100
                        or cat not in ("grocery", "pharmacy")
                    ):
                        raise ValueError("Valid store name and category required")
                    lat = float(request.POST.get("latitude", "30.35"))
                    lon = float(request.POST.get("longitude", "76.37"))
                    from math import isfinite

                    if (
                        not isfinite(lat)
                        or not isfinite(lon)
                        or not -90 <= lat <= 90
                        or not -180 <= lon <= 180
                    ):
                        raise ValueError("Invalid store coordinates")
                    s = Store(
                        owner=user, name=name, category=cat, latitude=lat, longitude=lon
                    )
                    s.full_clean()
                    s.save()
            login(request, user)
            return redirect("dashboard")
        except ValueError as e:
            messages.error(request, str(e))
        except IntegrityError:
            form.add_error("username", "That username is already in use.")
    return render(request, "register.html", {"form": form})


def context(request):
    return {
        "role": role(request.user),
        "balance": getattr(getattr(request.user, "profile", None), "balance", 0),
        "cart_count": sum(request.session.get("basket", {}).values()),
    }


def visible(user):
    r = role(user)
    qs = Order.objects.select_related("store", "customer", "courier").defer("rx_file")
    if r == "admin":
        return qs
    if r == "vendor":
        return qs.filter(store__owner=user)
    if r == "delivery":
        return qs.filter(courier=user)
    return qs.filter(customer=user) if r == "customer" else qs.none()


@login_required
def dashboard(request):
    c = context(request)
    r = c["role"]
    if not r:
        return HttpResponseForbidden("This account does not have a portal role.")
    orders = visible(request.user)
    counts = orders.aggregate(
        order_count=Count("pk"),
        done=Count("pk", filter=Q(status="delivered")),
        pending=Count("pk", filter=Q(status="placed")),
        sales=Sum("total", filter=Q(status="delivered")),
    )
    c.update(
        orders=Paginator(orders.order_by("-created", "-pk"), 15).get_page(
            request.GET.get("page")
        ),
        total_orders=counts["order_count"],
        delivered=counts["done"],
        pending=counts["pending"],
        sales=counts["sales"] or 0,
    )
    confirmed = list(orders.exclude(confirmed=None).values_list("created", "confirmed"))
    c["ocl"] = (
        round(median((end - start).total_seconds() for start, end in confirmed), 1)
        if confirmed
        else None
    )
    if r == "customer":
        q = request.GET.get("q", "").strip()
        cat = request.GET.get("category", "")
        p = Product.objects.filter(
            stock__store__approved=True,
            stock__store__owner__is_active=True,
            stock__quantity__gt=0,
        )
        if q:
            p = p.filter(name__icontains=q)
        if cat in ("grocery", "pharmacy"):
            p = p.filter(category=cat)
        c.update(
            products=p.annotate(low=Min("stock__price"))
            .distinct()
            .order_by("category", "name"),
            q=q,
            category=cat,
            gateway_enabled=gateway.enabled(),
            wallet_topup_enabled=settings.DEMO_WALLET_ENABLED,
            topup_token=signing.dumps(
                [request.user.pk, str(uuid4())], salt="demo-topup"
            ),
            ledger=request.user.ledger.all().order_by("-created")[:8],
        )
    elif r == "vendor":
        s = getattr(request.user, "store", None)
        c.update(
            store=s,
            stocks=s.stock.select_related("product") if s else [],
            catalog=(
                Product.objects.filter(category=s.category).exclude(stock__store=s)
                if s
                else []
            ),
            ledger=request.user.ledger.all().order_by("-created")[:8],
        )
    elif r == "admin":
        c.update(
            stores=Store.objects.select_related("owner").order_by("approved", "name"),
            events=Event.objects.select_related("actor")[:15],
            couriers=User.objects.filter(profile__role="delivery"),
        )
    return render(request, "dashboard.html", c)


@login_required
@require_POST
def cart_update(request):
    if role(request.user) != "customer":
        return HttpResponseForbidden()
    basket = request.session.get("basket", {})
    try:
        p = get_object_or_404(Product, pk=int(request.POST.get("product", "")))
        key = str(p.pk)
        q = int(request.POST.get("quantity", 1))
        q = q + basket.get(key, 0) if request.POST.get("mode") == "add" else q
        if not 0 <= q <= 99:
            raise ValueError()
        if q:
            basket[key] = q
        else:
            basket.pop(key, None)
        request.session["basket"] = basket
        request.session["basket_key"] = str(uuid4())
        messages.success(request, "Basket updated")
    except ValueError:
        messages.error(request, "Quantity must be between 0 and 99")
    return redirect("dashboard" if request.POST.get("mode") == "add" else "cart")


def getbasket(request):
    return {int(k): v for k, v in request.session.get("basket", {}).items()}


@login_required
def cart(request):
    if role(request.user) != "customer":
        return HttpResponseForbidden()
    b = getbasket(request)
    c = context(request)
    c["items"] = [
        {"product": p, "quantity": b[p.id]} for p in Product.objects.filter(id__in=b)
    ]
    c["rx"] = any(x["product"].prescription for x in c["items"])
    c.update(lat=request.GET.get("lat", "30.35"), lon=request.GET.get("lon", "76.37"))
    if b:
        try:
            lat, lon = float(c["lat"]), float(c["lon"])
            ranked, selected, total, terms = price_basket(b, lat, lon)
            key = request.session.get("basket_key")
            if not key:
                key = request.session["basket_key"] = str(uuid4())
            prices = {row.product_id: row.price for row in selected}
            for item in c["items"]:
                item["price"] = prices[item["product"].pk]
                item["subtotal"] = item["price"] * item["quantity"]
            c["quote"] = {
                "store": ranked[0]["name"],
                "total": total,
                "distance": ranked[0]["distance"],
            }
            c["quote_token"] = signing.dumps(
                [request.user.pk, key, terms], salt="checkout", compress=True
            )
        except ValueError as exc:
            c["quote_error"] = str(exc)
    return render(request, "cart.html", c)


@login_required
@require_POST
def place(request):
    if role(request.user) != "customer":
        return HttpResponseForbidden()
    try:
        user_id, key, terms = signing.loads(
            request.POST.get("quote_token", ""), salt="checkout", max_age=1800
        )
        if user_id != request.user.pk:
            raise signing.BadSignature()
        previous = (
            Order.objects.filter(customer=request.user, checkout_key=key)
            .only("pk")
            .first()
        )
        if previous:
            return redirect("detail", pk=previous.pk)
        if key != request.session.get("basket_key"):
            raise ValueError("Your basket changed. Review the current quote.")
        f = request.FILES.get("prescription")
        rx = None
        if f:
            if f.size > 3 * 1024 * 1024:
                raise ValueError("Maximum file size 3 MB")
            data = f.read()
            kind = (
                "application/pdf"
                if data.startswith(b"%PDF-")
                else (
                    "image/png"
                    if data.startswith(b"\x89PNG\r\n\x1a\n")
                    else "image/jpeg" if data.startswith(b"\xff\xd8\xff") else None
                )
            )
            if not kind:
                raise ValueError("Upload PDF, PNG or JPEG only")
            rx = (data, kind)
        o = checkout(
            request.user,
            getbasket(request),
            float(request.POST.get("lat", "30.35")),
            float(request.POST.get("lon", "76.37")),
            request.POST.get("address", ""),
            request.POST.get("payment", "cod"),
            rx,
            key=key,
            terms=terms,
        )
        request.session["basket"] = {}
        request.session.pop("basket_key", None)
        messages.success(request, "Order placed successfully")
        return redirect("detail", pk=o.pk)
    except signing.BadSignature:
        messages.error(request, "Review your current basket quote before checkout.")
        return redirect("cart")
    except (ValueError, InvalidOperation) as e:
        messages.error(request, str(e))
        return redirect("cart")


@login_required
def detail(request, pk):
    o = get_object_or_404(
        visible(request.user).prefetch_related(
            Prefetch("lines", queryset=Line.objects.select_related("stock__product")),
            "events",
        ),
        pk=pk,
    )
    c = context(request)
    c.update(
        order=o,
        revision=max((e.pk for e in o.events.all()), default=0),
        couriers=(
            User.objects.filter(
                profile__role="delivery", is_active=True, is_staff=False
            ).order_by("username")
            if c["role"] == "admin"
            else []
        ),
        reviewed=Review.objects.filter(order=o).exists(),
        steps=["placed", "confirmed", "out_for_delivery", "delivered"],
    )
    return render(request, "order.html", c)


@login_required
@require_POST
def action(request, pk):
    get_object_or_404(visible(request.user), pk=pk)
    try:
        transition(
            request.user, pk, request.POST.get("action"), request.POST.get("courier")
        )
        messages.success(request, "Order updated")
    except ValueError as exc:
        messages.error(request, str(exc))
    except Order.DoesNotExist:
        messages.error(request, "The order is unavailable.")
    return redirect("detail", pk=pk)


@login_required
def prescription(request, pk):
    if role(request.user) != "admin":
        return HttpResponseForbidden()
    o = get_object_or_404(Order, pk=pk)
    if not o.rx_file:
        return HttpResponse(status=404)
    res = HttpResponse(bytes(o.rx_file), content_type=o.rx_type)
    res["Content-Disposition"] = (
        'attachment; filename="demo-prescription.'
        + {"application/pdf": "pdf", "image/png": "png", "image/jpeg": "jpg"}.get(
            o.rx_type, "bin"
        )
        + '"'
    )
    res["X-Content-Type-Options"] = "nosniff"
    res["Cache-Control"] = "private, no-store"
    return res


@login_required
@require_POST
def rate(request, pk):
    if role(request.user) != "customer":
        return HttpResponseForbidden()
    try:
        review(
            request.user,
            pk,
            int(request.POST.get("rating", 0)),
            request.POST.get("comment", ""),
        )
        messages.success(request, "Review recorded")
    except (ValueError, Order.DoesNotExist):
        messages.error(request, "Review not allowed")
    return redirect("detail", pk=pk)


@login_required
@require_POST
def approve(request, pk):
    if role(request.user) != "admin":
        return HttpResponseForbidden()
    desired = request.POST.get("approved")
    if desired not in ("1", "0"):
        return HttpResponse("Choose an approval state.", status=400)
    with transaction.atomic():
        s = get_object_or_404(Store.objects.select_for_update(), pk=pk)
        if s.approved != (desired == "1"):
            s.approved = desired == "1"
            s.save(update_fields=["approved"])
            audit(request.user, f"{s.name}: approval = {s.approved}")
    return redirect("dashboard")


@login_required
@require_POST
def inventory(request):
    if role(request.user) != "vendor":
        return HttpResponseForbidden()
    s = get_object_or_404(Store, owner=request.user)
    if not s.approved:
        messages.error(request, "Store approval required")
        return redirect("dashboard")
    try:
        p = get_object_or_404(
            Product, pk=int(request.POST.get("product", "")), category=s.category
        )
        qty = int(request.POST.get("quantity", ""))
        price = Decimal(request.POST.get("price", ""))
        if (
            not 0 <= qty <= 100000
            or not price.is_finite()
            or not Decimal(".01") <= price <= Decimal("99999999.99")
            or price != price.quantize(Decimal(".01"))
        ):
            raise ValueError()
        with transaction.atomic():
            locked = Store.objects.select_for_update().get(pk=s.pk)
            if not locked.approved:
                raise ValueError("Store approval required")
            current = (
                Stock.objects.select_for_update().filter(store=s, product=p).first()
            )
            if current and (
                request.POST.get("original_quantity") != str(current.quantity)
                or request.POST.get("original_price") != str(current.price)
            ):
                messages.error(
                    request,
                    "This listing changed. Review its current stock and price before saving.",
                )
                return redirect("dashboard")
            Stock.objects.update_or_create(
                store=s, product=p, defaults={"quantity": qty, "price": price}
            )
            audit(request.user, f"Updated {p.name} inventory")
        messages.success(request, "Inventory saved")
    except (ValueError, InvalidOperation):
        messages.error(request, "Enter a valid stock count and price")
    return redirect("dashboard")


@login_required
def order_status(request, pk):
    order = get_object_or_404(visible(request.user), pk=pk)
    response = JsonResponse(
        {
            "status": order.status,
            "label": order.get_status_display(),
            "rx_status": order.rx_status,
            "courier": order.courier.username if order.courier else None,
            "revision": order.events.order_by("-pk")
            .values_list("pk", flat=True)
            .first()
            or 0,
        }
    )
    response["Cache-Control"] = "private, no-store"
    return response


@login_required
@require_POST
def wallet_topup(request):
    if role(request.user) != "customer" or not settings.DEMO_WALLET_ENABLED:
        return HttpResponseForbidden()
    try:
        user_id, key = signing.loads(
            request.POST.get("token", ""), salt="demo-topup", max_age=1800
        )
        if user_id != request.user.pk:
            raise signing.BadSignature()
        amount = Decimal(request.POST.get("amount", ""))
        if (
            not amount.is_finite()
            or not 1 <= amount <= 1000
            or amount != amount.quantize(Decimal(".01"))
        ):
            raise ValueError(
                "Enter a demo credit amount from ₹1 to ₹1,000 with up to two decimal places."
            )
        credit(request.user, amount, "Demo wallet top-up", key=key)
        messages.success(request, "Demo credits recorded in your wallet.")
    except (signing.BadSignature, InvalidOperation):
        messages.error(request, "Refresh your wallet and enter a valid amount.")
    except ValueError as exc:
        messages.error(request, str(exc))
    return redirect("dashboard")


from collections import defaultdict
from decimal import Decimal
from datetime import timedelta
from uuid import uuid4

from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import Avg, F
from django.utils import timezone

from .models import Event, Ledger, Line, Order, Product, Profile, Review, Stock, Store
from .routing import rank


def offer_deadline():
    return timezone.now() + timedelta(minutes=10)


def role(user):
    if user.is_staff:
        return "admin"
    return getattr(getattr(user, "profile", None), "role", None)


def audit(actor, message, order=None):
    Event.objects.create(actor=actor, message=message, order=order)


@transaction.atomic
def credit(user, amount, reason, order=None, *, key=None):
    profile = Profile.objects.select_for_update().get(user=user)
    if key and Ledger.objects.filter(user=user, request_key=key).exists():
        return
    balance = profile.balance + amount
    if balance < 0:
        raise ValueError("Your wallet has insufficient credits.")
    if balance > Decimal("9999999999.99"):
        raise ValueError("This transaction exceeds the wallet limit.")
    if key and balance > 10000:
        raise ValueError("Demo top-ups can bring your balance up to ₹10,000.")
    profile.balance = balance
    profile.save(update_fields=["balance"])
    Ledger.objects.create(
        user=user, amount=amount, reason=reason, order=order, request_key=key
    )


def candidates(basket, lat, lon, locked=False):
    # A single category can fulfil an order. Lock stores before their stock,
    # always in primary-key order, matching inventory edits and cancellations.
    categories = Product.objects.filter(pk__in=basket).values("category")
    stores = Store.objects.filter(
        approved=True, owner__is_active=True, category__in=categories
    ).order_by("pk")
    if locked:
        stores = stores.select_for_update(of=("self",))
    stores = list(stores)
    rows = Stock.objects.filter(store__in=stores, product_id__in=basket).order_by("pk")
    if locked:
        rows = rows.select_for_update()
    rows = list(rows)
    quantities = defaultdict(dict)
    for row in rows:
        quantities[row.store_id][row.product_id] = row.quantity
    data = [
        dict(
            id=s.pk,
            name=s.name,
            approved=s.approved,
            lat=s.latitude,
            lon=s.longitude,
            reliability=s.reliability,
            stock=quantities[s.pk],
        )
        for s in stores
    ]
    return rank(data, basket, lat, lon), rows


def price_basket(basket, lat, lon, *, locked=False):
    ranked, stock = candidates(basket, lat, lon, locked)
    if not ranked:
        raise ValueError(
            "No approved store can fill this basket. Order grocery and pharmacy items separately, or reduce quantities."
        )
    winner = ranked[0]
    selected = [s for s in stock if s.store_id == winner["id"]]
    total = sum(s.price * basket[s.product_id] for s in selected)
    if total > Decimal("9999999999.99"):
        raise ValueError("This basket exceeds the order value limit.")
    terms = {
        "store": winner["id"],
        "items": sorted(
            [[s.product_id, basket[s.product_id], str(s.price)] for s in selected]
        ),
        "coordinates": [lat, lon],
    }
    return ranked, selected, total, terms


@transaction.atomic
def checkout(
    user, basket, lat, lon, address, payment, rx=None, *, key=None, terms=None
):
    if role(user) != "customer":
        raise ValueError("Customers only.")
    if key:
        # Serialize retries even for COD and before checking remaining stock.
        User.objects.select_for_update(no_key=True).get(pk=user.pk)
        previous = Order.objects.filter(customer=user, checkout_key=key).first()
        if previous:
            return previous
    if not address.strip() or len(address) > 240 or payment not in ("cod", "wallet"):
        raise ValueError("Enter a delivery address and choose a payment method.")
    if not basket or any(
        type(q) is not int or not 1 <= q <= 99 for q in basket.values()
    ):
        raise ValueError(
            "Add at least one item and choose quantities between 1 and 99."
        )
    products = list(Product.objects.filter(pk__in=basket))
    if len(products) != len(basket):
        raise ValueError("One or more products are no longer available.")
    needs_rx = any(p.prescription for p in products)
    if needs_rx and not rx:
        raise ValueError("Upload a fictional prescription for this item.")
    ranked, selected, total, current = price_basket(basket, lat, lon, locked=True)
    if terms is not None and terms != current:
        raise ValueError(
            "Your basket, store or prices changed. Review the updated quote before placing your order."
        )
    winner = ranked[0]
    order = Order.objects.create(
        customer=user,
        checkout_key=key,
        store_id=winner["id"],
        total=total,
        address=address.strip(),
        latitude=lat,
        longitude=lon,
        payment=payment,
        score=winner["score"],
        distance=winner["distance"],
        candidates=ranked,
        offer_expires=None if needs_rx else offer_deadline(),
        rx_status="pending" if needs_rx else "not_required",
        rx_file=rx[0] if needs_rx else None,
        rx_type=rx[1] if needs_rx else "",
    )
    for listing in selected:
        quantity = basket[listing.product_id]
        changed = Stock.objects.filter(pk=listing.pk, quantity__gte=quantity).update(
            quantity=F("quantity") - quantity
        )
        if changed != 1:
            raise ValueError("Stock changed. Review your basket and try again.")
        Line.objects.create(
            order=order, stock=listing, quantity=quantity, price=listing.price
        )
    if payment == "wallet":
        credit(user, -total, "Order debit", order)
    audit(user, "Order placed and stock reserved", order)
    return order


def _cancel(order):
    Store.objects.select_for_update().get(pk=order.store_id)
    for line in order.lines.order_by("stock_id"):
        Stock.objects.filter(pk=line.stock_id).update(
            quantity=F("quantity") + line.quantity
        )
    if order.payment == "wallet":
        credit(order.customer, order.total, "Cancellation refund", order)
    order.status = "cancelled"


def _retry_store(order):
    lines = list(order.lines.select_related("stock").order_by("pk"))
    basket = {line.stock.product_id: line.quantity for line in lines}
    ranked, stocks = candidates(basket, order.latitude, order.longitude, locked=True)
    order.declined_stores = [*order.declined_stores, order.store_id]
    ranked = [c for c in ranked if c["id"] not in order.declined_stores]
    store = Store.objects.select_for_update().get(pk=order.store_id)
    store.reliability = max(0, store.reliability - 0.1)
    store.save(update_fields=["reliability"])
    if not ranked:
        _cancel(order)
        order.offer_expires = None
        return "No remaining store can fill the basket. Order cancelled and reservation released."
    winner = ranked[0]
    available = {s.product_id: s for s in stocks if s.store_id == winner["id"]}
    for line in lines:
        replacement = available[line.stock.product_id]
        Stock.objects.filter(pk=line.stock_id).update(quantity=F("quantity") + line.quantity)
        Stock.objects.filter(pk=replacement.pk).update(quantity=F("quantity") - line.quantity)
        # The replacement store fulfils the customer's original receipt price.
        line.stock = replacement
        line.save(update_fields=["stock"])
    order.store_id = winner["id"]
    order.score, order.distance = winner["score"], winner["distance"]
    order.candidates = ranked
    order.offer_expires = offer_deadline()
    return f"Reservation moved from {store.name} to {winner['name']} at the original receipt price."


def _retry_courier(order):
    order.declined_couriers = [*order.declined_couriers, order.courier_id]
    replacement = User.objects.filter(profile__role="delivery", is_active=True, is_staff=False).exclude(
        pk__in=order.declined_couriers
    ).order_by("pk").first()
    order.courier = replacement
    order.courier_accepted = False
    order.offer_expires = offer_deadline() if replacement else None
    if replacement:
        return f"Delivery offered to {replacement.username}."
    return "No remaining courier. Administrator assignment required."


def _expire_locked(order):
    if order.status == "placed" and order.rx_status in ("verified", "not_required"):
        message = _retry_store(order)
    elif order.status == "confirmed" and order.courier_id and not order.courier_accepted:
        message = _retry_courier(order)
    else:
        order.offer_expires = None
        order.save(update_fields=["offer_expires"])
        return
    order.save()
    audit(None, "Offer expired. " + message, order)


@transaction.atomic
def expire_offer(order_id):
    order = Order.objects.select_for_update().defer("rx_file").get(pk=order_id)
    if order.offer_expires and order.offer_expires <= timezone.now():
        _expire_locked(order)


@transaction.atomic
def transition(user, order_id, action, courier_id=None):
    order = Order.objects.select_for_update().defer("rx_file").get(pk=order_id)
    if order.offer_expires and order.offer_expires <= timezone.now():
        _expire_locked(order)
        return order
    actor_role = role(user)
    vendor = actor_role == "vendor" and order.store.owner_id == user.pk
    rider = actor_role == "delivery" and order.courier_id == user.pk
    customer = actor_role == "customer" and order.customer_id == user.pk
    message = ""
    if (
        action in ("verify", "reject")
        and actor_role == "admin"
        and order.status == "placed"
        and order.rx_status == "pending"
    ):
        order.rx_status = "verified" if action == "verify" else "rejected"
        message = f"Prescription {order.rx_status}"
        order.offer_expires = offer_deadline() if action == "verify" else None
        if action == "reject":
            _cancel(order)
    elif (
        action == "confirm"
        and vendor
        and order.status == "placed"
        and order.rx_status in ("not_required", "verified")
    ):
        if not Store.objects.select_for_update().get(pk=order.store_id).approved:
            raise ValueError("A suspended store cannot confirm new orders.")
        order.status = "confirmed"
        order.confirmed = timezone.now()
        order.offer_expires = None
        message = "Store confirmed the order"
    elif action == "decline_store" and vendor and order.status == "placed" and order.rx_status in ("verified", "not_required"):
        message = "Store declined. " + _retry_store(order)
    elif action == "assign" and actor_role == "admin" and order.status == "confirmed" and not order.courier_accepted:
        courier = User.objects.filter(
            pk=courier_id, profile__role="delivery", is_staff=False, is_active=True
        ).first()
        if not courier:
            raise ValueError("Choose an active delivery partner.")
        order.offer_expires = offer_deadline()
        order.courier = courier
        message = f"Assigned delivery to {courier.username}"
    elif action == "decline_delivery" and rider and order.status == "confirmed" and not order.courier_accepted:
        message = "Courier declined. " + _retry_courier(order)
    elif action == "accept_delivery" and rider and order.status == "confirmed" and not order.courier_accepted:
        order.courier_accepted = True
        order.offer_expires = None
        message = "Courier accepted the delivery"
    elif action == "dispatch" and rider and order.status == "confirmed":
        order.status = "out_for_delivery"
        order.courier_accepted = True
        order.offer_expires = None
        message = "Delivery partner collected the order"
    elif action == "deliver" and rider and order.status == "out_for_delivery":
        order.status = "delivered"
        order.delivered = timezone.now()
        if order.payment == "wallet":
            credit(order.store.owner, order.total, "Vendor settlement", order)
        message = "Order delivered"
    elif (
        action == "cancel"
        and order.status == "placed"
        and (actor_role == "admin" or customer)
    ):
        _cancel(order)
        order.offer_expires = None
        message = "Order cancelled and stock restored"
    else:
        raise ValueError(
            "This action is unavailable for your role or the current order status."
        )
    order.save()
    audit(user, message, order)
    return order


@transaction.atomic
def review(user, pk, rating, comment):
    order = (
        Order.objects.select_for_update()
        .defer("rx_file")
        .get(pk=pk, customer=user, status="delivered")
    )
    if role(user) != "customer" or not 1 <= rating <= 5 or len(comment) > 240:
        raise ValueError(
            "Choose a rating from 1 to 5 and a comment under 241 characters."
        )
    if Review.objects.filter(order=order).exists():
        raise ValueError("You have already reviewed this order.")
    store = Store.objects.select_for_update().get(pk=order.store_id)
    Review.objects.create(order=order, rating=rating, comment=comment.strip())
    store.reliability = Review.objects.filter(order__store=store).aggregate(
        average=Avg("rating")
    )["average"]
    store.save(update_fields=["reliability"])
    audit(user, "Customer reviewed the store", order)

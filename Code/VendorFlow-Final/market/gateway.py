"""Stripe test-mode Checkout for fictional demo-wallet credits."""
from decimal import Decimal
import hashlib
import hmac
import json
import time
from urllib import error, parse, request as http
from uuid import UUID

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core import signing
from django.http import HttpResponse
from django.shortcuts import redirect
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .services import credit, role


def enabled():
    return settings.STRIPE_TEST_KEY.startswith("sk_test_") and bool(settings.STRIPE_WEBHOOK_SECRET)


@login_required
@require_POST
def begin(request):
    if not enabled() or role(request.user) != "customer":
        return HttpResponse(status=403)
    try:
        amount = int(request.POST["rupees"])
        uid, key = signing.loads(request.POST["token"], salt="demo-topup", max_age=1800)
        if uid != request.user.pk or not 1 <= amount <= 1000:
            raise ValueError
        binding = signing.dumps([uid, key, amount], salt="stripe-topup")
    except (KeyError, ValueError, signing.BadSignature):
        return HttpResponse("Review the wallet amount and try again.", status=400)
    back = request.build_absolute_uri(reverse("dashboard")) + "#wallet"
    data = {"mode":"payment", "success_url":back, "cancel_url":back, "client_reference_id":binding,
            "line_items[0][quantity]":1, "line_items[0][price_data][currency]":"inr",
            "line_items[0][price_data][unit_amount]":amount*100,
            "line_items[0][price_data][product_data][name]":"VendorFlow demo credits"}
    call = http.Request("https://api.stripe.com/v1/checkout/sessions", data=parse.urlencode(data).encode(),
                        headers={"Authorization":"Bearer " + settings.STRIPE_TEST_KEY,
                                 "Idempotency-Key":str(key)})
    try:
        with http.urlopen(call, timeout=10) as response:
            url = json.load(response)["url"]
        if parse.urlsplit(url).scheme != "https" or parse.urlsplit(url).hostname != "checkout.stripe.com":
            raise ValueError
    except (error.URLError, TimeoutError, ValueError, KeyError):
        messages.error(request, "The test payment provider is unavailable. Your wallet balance is unchanged.")
        return redirect("dashboard")
    return redirect(url)


@csrf_exempt
@require_POST
def webhook(request):
    if not enabled():
        return HttpResponse(status=404)
    body = request.body
    fields = [part.split("=", 1) for part in request.headers.get("Stripe-Signature", "").split(",") if "=" in part]
    try:
        stamp = next(v for k, v in fields if k == "t")
        if abs(time.time() - int(stamp)) > 300:
            raise ValueError
        expected = hmac.new(settings.STRIPE_WEBHOOK_SECRET.encode(), stamp.encode()+b"."+body, hashlib.sha256).hexdigest()
        if not any(hmac.compare_digest(expected, v) for k, v in fields if k == "v1"):
            raise ValueError
        event = json.loads(body)
        if event["type"] not in ("checkout.session.completed", "checkout.session.async_payment_succeeded") or event["livemode"]:
            return HttpResponse(status=200)
        session = event["data"]["object"]
        if session["payment_status"] != "paid":
            return HttpResponse(status=200)
        uid, key, amount = signing.loads(session["client_reference_id"], salt="stripe-topup")
        if session["currency"] != "inr" or not 1 <= amount <= 1000 or amount*100 != session["amount_total"]:
            raise ValueError
        user = User.objects.get(pk=uid)
        credit(user, Decimal(amount), "Test gateway top-up", key=UUID(key))
    except (ValueError, TypeError, KeyError, signing.BadSignature, StopIteration, User.DoesNotExist):
        return HttpResponse(status=400)
    return HttpResponse(status=200)

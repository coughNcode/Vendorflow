import hashlib
import hmac
import json
import time
from uuid import uuid4

from django.contrib.auth.models import User
from django.core import signing
from django.test import TestCase, override_settings
from django.urls import reverse
from .models import Ledger, Profile


@override_settings(STRIPE_TEST_KEY="sk_test_fixture", STRIPE_WEBHOOK_SECRET="fixture")
class GatewayTests(TestCase):
    def test_only_settled_test_payment_credits_once(self):
        user = User.objects.create_user("buyer")
        Profile.objects.create(user=user, role="customer")
        reference = signing.dumps([user.pk, str(uuid4()), 40], salt="stripe-topup")
        session = {"currency":"inr", "amount_total":4000, "client_reference_id":reference, "payment_status":"unpaid"}
        def send():
            body = json.dumps({"type":"checkout.session.completed", "livemode":False, "data":{"object":session}}).encode()
            stamp = str(int(time.time()))
            mac = hmac.new(b"fixture", stamp.encode()+b"."+body, hashlib.sha256).hexdigest()
            return self.client.post(reverse("gateway_webhook"), body, content_type="application/json",
                                    HTTP_STRIPE_SIGNATURE=f"t={stamp},v1={mac}")
        self.assertEqual(send().status_code, 200)
        self.assertFalse(Ledger.objects.exists())
        session["payment_status"] = "paid"
        for _ in range(2):
            self.assertEqual(send().status_code, 200)
        self.assertEqual(Ledger.objects.count(), 1)
        self.assertEqual(Profile.objects.get(user=user).balance, 40)

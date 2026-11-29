from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from threading import Barrier
from uuid import uuid4

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.db import IntegrityError, close_old_connections, connections, transaction
from django.test import (
    Client,
    TestCase,
    TransactionTestCase,
    override_settings,
    skipUnlessDBFeature,
)
from django.urls import reverse

from .models import Ledger, Order, Product, Profile, Stock, Store
from .services import checkout, transition


class PortalIntegrityTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo")
        cls.customer = User.objects.get(username="customer")
        cls.admin = User.objects.get(username="admin")
        cls.vendor = User.objects.get(username="vendor")
        cls.apple = Product.objects.get(name="Fresh apples")
        cls.listing = Stock.objects.get(store=cls.vendor.store, product=cls.apple)

    def checkout_form(self, product=None):
        self.client.force_login(self.customer)
        product = product or self.apple
        self.client.post(reverse("cart_update"), {"product": product.pk, "mode": "add"})
        cart = self.client.get(reverse("cart"))
        return {
            "address": "Fictional campus",
            "lat": "30.35",
            "lon": "76.37",
            "payment": "wallet",
            "quote_token": cart.context["quote_token"],
        }

    def test_quote_is_required_and_repriced_under_lock(self):
        form = self.checkout_form()
        self.client.post(reverse("checkout"), {**form, "quote_token": ""})
        self.assertFalse(Order.objects.exists())
        Stock.objects.filter(pk=self.listing.pk).update(price=150)
        self.client.post(reverse("checkout"), form)
        self.assertFalse(Order.objects.exists())
        self.assertEqual(
            self.client.get(reverse("cart")).context["quote"]["total"], 150
        )
        self.assertEqual(Profile.objects.get(user=self.customer).balance, 1500)

    def test_checkout_replay_leaves_new_basket_untouched(self):
        form = self.checkout_form()
        first = self.client.post(reverse("checkout"), form)
        self.client.post(
            reverse("cart_update"), {"product": self.apple.pk, "quantity": 3}
        )
        again = self.client.post(reverse("checkout"), form)
        self.assertEqual(first.url, again.url)
        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(Ledger.objects.filter(order__isnull=False).count(), 1)
        self.assertEqual(self.client.session["basket"], {str(self.apple.pk): 3})

    def test_inventory_edit_after_reservation_requires_fresh_values(self):
        form = self.checkout_form()
        self.client.post(reverse("checkout"), form)
        self.client.force_login(self.vendor)
        change = {
            "product": self.apple.pk,
            "price": "142.50",
            "quantity": 40,
            "original_quantity": "35",
            "original_price": "140.00",
        }
        self.client.post(reverse("inventory"), change)
        self.listing.refresh_from_db()
        self.assertEqual(self.listing.quantity, 34)
        change["original_quantity"] = "34"
        self.client.post(reverse("inventory"), change)
        self.listing.refresh_from_db()
        self.assertEqual(
            (self.listing.quantity, self.listing.price), (40, Decimal("142.50"))
        )

    def test_upload_download_verification_and_privacy(self):
        form = self.checkout_form(Product.objects.get(prescription=True))
        self.client.post(
            reverse("checkout"),
            {**form, "prescription": SimpleUploadedFile("bad.txt", b"plain text")},
        )
        self.assertFalse(Order.objects.exists())
        file = SimpleUploadedFile(
            "demo.pdf", b"%PDF-1.4\nFictional test fixture\n%%EOF"
        )
        self.client.post(reverse("checkout"), {**form, "prescription": file})
        order = Order.objects.get()
        url = reverse("prescription", args=[order.pk])
        self.assertEqual(self.client.get(url).status_code, 403)
        self.client.force_login(self.admin)
        result = self.client.get(url)
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result["Content-Type"], "application/pdf")
        self.assertIn("no-store", result["Cache-Control"])
        self.assertIn("attachment", result["Content-Disposition"])

    @override_settings(DEMO_WALLET_ENABLED=True)
    def test_demo_topup_is_bounded_and_repeat_safe(self):
        self.client.force_login(self.customer)
        token = self.client.get(reverse("dashboard")).context["topup_token"]
        for value in ["1.005", "0", "1001", "NaN", "125.25", "125.25"]:
            self.client.post(reverse("wallet_topup"), {"amount": value, "token": token})
        self.assertEqual(
            Profile.objects.get(user=self.customer).balance, Decimal("1625.25")
        )
        self.assertEqual(Ledger.objects.filter(reason="Demo wallet top-up").count(), 1)

    @override_settings(DEMO_WALLET_ENABLED=False)
    def test_disabled_topup(self):
        self.client.force_login(self.customer)
        self.assertEqual(self.client.post(reverse("wallet_topup")).status_code, 403)

    def test_visibility_status_and_analytics_are_scoped(self):
        order = checkout(self.customer, {self.apple.pk: 1}, 30.35, 76.37, "Demo", "cod")
        for username in ["pharmacy", "rider"]:
            self.client.force_login(User.objects.get(username=username))
            self.assertEqual(
                self.client.get(reverse("order_status", args=[order.pk])).status_code,
                404,
            )
            self.assertEqual(
                self.client.get(reverse("dashboard")).context["total_orders"], 0
            )
        self.client.force_login(self.vendor)
        self.assertEqual(
            self.client.get(reverse("order_status", args=[order.pk])).json()["status"],
            "placed",
        )
        self.assertEqual(self.client.get(reverse("dashboard")).context["pending"], 1)

    def test_suspension_is_idempotent_and_blocks_confirmation(self):
        order = checkout(self.customer, {self.apple.pk: 1}, 30.35, 76.37, "Demo", "cod")
        self.client.force_login(self.admin)
        for _ in range(2):
            self.client.post(
                reverse("approve", args=[self.vendor.store.pk]), {"approved": "0"}
            )
        with self.assertRaisesMessage(ValueError, "suspended"):
            transition(self.vendor, order.pk, "confirm")
        transition(self.customer, order.pk, "cancel")
        self.listing.refresh_from_db()
        self.assertEqual(self.listing.quantity, 35)

    def test_session_csrf_and_post_only_writes(self):
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 302)
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.customer)
        self.assertEqual(client.get(reverse("cart_update")).status_code, 405)
        self.assertEqual(
            client.post(reverse("cart_update"), {"product": self.apple.pk}).status_code,
            403,
        )
        self.assertEqual(client.get(reverse("logout")).status_code, 405)

    def test_database_rejects_invalid_price_and_balance(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Stock.objects.filter(pk=self.listing.pk).update(price=0)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Profile.objects.filter(user=self.customer).update(balance=-1)


@skipUnlessDBFeature("has_select_for_update")
class ConcurrentCheckoutTests(TransactionTestCase):
    def setUp(self):
        call_command("seed_demo")
        self.customer = User.objects.get(username="customer")
        self.apple = Product.objects.get(name="Fresh apples")
        listing = Stock.objects.get(store__owner__username="vendor", product=self.apple)
        Stock.objects.filter(product=self.apple).update(quantity=0)
        Stock.objects.filter(pk=listing.pk).update(quantity=1)

    def race(self, keys):
        barrier = Barrier(2)

        def worker(key):
            close_old_connections()
            try:
                user = User.objects.get(pk=self.customer.pk)
                barrier.wait(timeout=10)
                order = checkout(
                    user, {self.apple.pk: 1}, 30.35, 76.37, "Demo", "wallet", key=key
                )
                return order.pk
            except ValueError:
                return None
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as pool:
            return list(pool.map(worker, keys))

    def test_duplicate_wallet_checkout_debits_once(self):
        key = uuid4()
        results = self.race([key, key])
        self.assertIsNotNone(results[0])
        self.assertEqual(results[0], results[1])
        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(Ledger.objects.filter(reason="Order debit").count(), 1)

    def test_two_requests_for_last_unit(self):
        results = self.race([uuid4(), uuid4()])
        self.assertEqual(results.count(None), 1)
        self.assertFalse(
            Stock.objects.filter(product=self.apple, quantity__gt=0).exists()
        )
        self.assertEqual(Profile.objects.get(user=self.customer).balance, 1360)

from decimal import Decimal
from django.test import TestCase
from django.core.management import call_command
from django.contrib.auth.models import User
from django.urls import reverse
from .models import Store, Product, Stock, Order, Ledger, Profile, Review
from .services import checkout, transition, review


class Workflows(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", verbosity=0)

    def setUp(self):
        self.customer = User.objects.get(username="customer")
        self.admin = User.objects.get(username="admin")
        self.rider = User.objects.get(username="rider")
        self.vendor = User.objects.get(username="vendor")
        self.apple = Product.objects.get(name="Fresh apples")
        self.store = self.vendor.store

    def order(self, payment="wallet", product=None, rx=None):
        return checkout(
            self.customer,
            {(product or self.apple).id: 2},
            30.35,
            76.37,
            "Demo campus",
            payment,
            rx,
        )

    def test_full_lifecycle_and_settlement(self):
        o = self.order()
        self.assertEqual(o.store, self.store)
        self.assertEqual(o.total, Decimal("280"))
        self.assertEqual(
            Stock.objects.get(store=self.store, product=self.apple).quantity, 33
        )
        self.assertEqual(Profile.objects.get(user=self.customer).balance, 1220)
        transition(self.vendor, o.pk, "confirm")
        transition(self.admin, o.pk, "assign", self.rider.pk)
        transition(self.rider, o.pk, "dispatch")
        transition(self.rider, o.pk, "deliver")
        o.refresh_from_db()
        self.assertEqual(o.status, "delivered")
        self.assertEqual(Profile.objects.get(user=self.vendor).balance, 280)
        with self.assertRaises(ValueError):
            transition(self.rider, o.pk, "deliver")
        self.assertEqual(Ledger.objects.filter(order=o).count(), 2)
        review(self.customer, o.pk, 5, "Great")
        self.store.refresh_from_db()
        self.assertEqual(self.store.reliability, 5)

    def test_cancel_refunds_and_restocks(self):
        o = self.order()
        transition(self.customer, o.pk, "cancel")
        self.assertEqual(Profile.objects.get(user=self.customer).balance, 1500)
        self.assertEqual(
            Stock.objects.get(store=self.store, product=self.apple).quantity, 35
        )
        with self.assertRaises(ValueError):
            transition(self.customer, o.pk, "cancel")

    def test_partial_stock_cannot_qualify(self):
        milk = Product.objects.get(name="Toned milk")
        Stock.objects.filter(store=self.store, product=milk).update(quantity=0)
        o = checkout(
            self.customer,
            {self.apple.pk: 1, milk.pk: 1},
            30.35,
            76.37,
            "Demo campus",
            "cod",
        )
        self.assertEqual(o.store.owner.username, "vendor2")

    def test_mixed_category_rejected(self):
        bandage = Product.objects.get(name="Bandage")
        with self.assertRaises(ValueError):
            checkout(
                self.customer,
                {self.apple.pk: 1, bandage.pk: 1},
                30.35,
                76.37,
                "Demo campus",
                "cod",
            )
        self.assertFalse(Order.objects.exists())

    def test_insufficient_wallet_rolls_back(self):
        Profile.objects.filter(user=self.customer).update(balance=1)
        with self.assertRaises(ValueError):
            self.order()
        self.assertFalse(Order.objects.exists())
        self.assertEqual(
            Stock.objects.get(store=self.store, product=self.apple).quantity, 35
        )

    def test_rx_requires_verification(self):
        p = Product.objects.get(prescription=True)
        with self.assertRaises(ValueError):
            self.order("cod", p)
        o = self.order("cod", p, (b"%PDF-1.4", "application/pdf"))
        with self.assertRaises(ValueError):
            transition(o.store.owner, o.pk, "confirm")
        transition(self.admin, o.pk, "verify")
        transition(o.store.owner, o.pk, "confirm")
        o.refresh_from_db()
        self.assertEqual(o.status, "confirmed")

    def test_rx_rejection_refunds(self):
        p = Product.objects.get(prescription=True)
        o = self.order("wallet", p, (b"%PDF-1.4", "application/pdf"))
        transition(self.admin, o.pk, "reject")
        o.refresh_from_db()
        self.assertEqual(o.status, "cancelled")
        self.assertEqual(o.rx_status, "rejected")
        self.assertEqual(Profile.objects.get(user=self.customer).balance, 1500)

    def test_role_access_and_private_order(self):
        o = self.order("cod")
        self.client.force_login(self.rider)
        self.assertEqual(
            self.client.get(reverse("detail", args=[o.pk])).status_code, 404
        )
        self.assertEqual(
            self.client.post(reverse("approve", args=[self.store.pk])).status_code, 403
        )
        self.assertEqual(
            self.client.get(reverse("prescription", args=[o.pk])).status_code, 403
        )
        with self.assertRaises(ValueError):
            transition(self.rider, o.pk, "dispatch")

    def test_customer_cart_and_checkout(self):
        self.client.force_login(self.customer)
        self.assertEqual(self.client.get("/dashboard/").status_code, 200)
        self.client.post("/cart/update/", {"product": self.apple.pk, "mode": "add"})
        cart = self.client.get("/cart/")
        self.assertEqual(cart.status_code, 200)
        res = self.client.post(
            "/checkout/",
            {
                "address": "Demo campus",
                "quote_token": cart.context["quote_token"],
                "lat": "30.35",
                "lon": "76.37",
                "payment": "cod",
            },
        )
        self.assertEqual(res.status_code, 302)
        o = Order.objects.get()
        self.assertEqual(
            self.client.get(reverse("detail", args=[o.pk])).status_code, 200
        )

    def test_all_role_pages(self):
        for u in (self.customer, self.admin, self.vendor, self.rider):
            self.client.force_login(u)
            self.assertEqual(self.client.get("/dashboard/").status_code, 200)

    def test_approval_and_inventory_permissions(self):
        self.client.force_login(self.admin)
        self.client.post(reverse("approve", args=[self.store.pk]), {"approved": "0"})
        self.store.refresh_from_db()
        self.assertFalse(self.store.approved)
        self.client.force_login(self.vendor)
        self.client.post(
            "/inventory/", {"product": self.apple.pk, "price": "1", "quantity": "1"}
        )
        self.assertEqual(
            Stock.objects.get(store=self.store, product=self.apple).quantity, 35
        )

    def test_register_vendor_pending(self):
        res = self.client.post(
            "/register/",
            {
                "username": "newvendor",
                "password1": "StrongDemoPassword!88",
                "password2": "StrongDemoPassword!88",
                "role": "vendor",
                "store": "New shop",
                "category": "grocery",
                "latitude": "30.35",
                "longitude": "76.37",
            },
        )
        self.assertEqual(res.status_code, 302)
        self.assertFalse(Store.objects.get(owner__username="newvendor").approved)

    def test_declined_store_reassigns_and_exhaustion_refunds_once(self):
        order = self.order()
        transition(self.vendor, order.pk, "decline_store")
        order.refresh_from_db()
        self.assertEqual(order.store.name, "Daily Essentials")
        self.assertEqual(order.total, Decimal("280"))
        self.assertEqual(order.lines.get().stock.store, order.store)
        self.assertEqual(Stock.objects.get(product=self.apple, store=self.store).quantity, 35)
        self.assertEqual(order.lines.get().stock.quantity, 43)
        with self.assertRaises(ValueError):
            transition(self.vendor, order.pk, "confirm")
        transition(order.store.owner, order.pk, "decline_store")
        order.refresh_from_db()
        self.assertEqual(order.status, "cancelled")
        self.assertEqual(order.lines.get().stock.quantity, 45)
        self.assertEqual(Profile.objects.get(user=self.customer).balance, 1500)
        self.assertEqual(Ledger.objects.filter(order=order, reason="Cancellation refund").count(), 1)

    def test_expired_courier_offer_and_acceptance(self):
        from django.utils import timezone
        from .services import expire_offer
        order = self.order()
        transition(self.vendor, order.pk, "confirm")
        transition(self.admin, order.pk, "assign", self.rider.pk)
        Order.objects.filter(pk=order.pk).update(offer_expires=timezone.now())
        expire_offer(order.pk)
        order.refresh_from_db()
        self.assertEqual(order.courier.username, "rider2")
        transition(order.courier, order.pk, "accept_delivery")
        order.refresh_from_db()
        self.assertIsNone(order.offer_expires)
        self.assertTrue(order.courier_accepted)
        transition(order.courier, order.pk, "dispatch")
        transition(order.courier, order.pk, "deliver")

"""Run with manage.py test market.browser_checks (requires Playwright Chromium)."""

import os
from pathlib import Path

from django.conf import settings
from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.core.management import call_command
from django.test import override_settings
from playwright.sync_api import expect, sync_playwright

from .models import Ledger, Order, Product, Stock, Store


@override_settings(
    DEMO_WALLET_ENABLED=True,
    SECURE_SSL_REDIRECT=False,
    SESSION_COOKIE_SECURE=False,
    CSRF_COOKIE_SECURE=False,
)
class BrowserJourneys(StaticLiveServerTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # Playwright owns an event loop on this synchronous test thread only.
        from unittest.mock import patch
        env = patch.dict(os.environ, {"DJANGO_ALLOW_ASYNC_UNSAFE": "true"})
        env.start()
        cls.addClassCleanup(env.stop)
        cls.driver = sync_playwright().start()
        cls.addClassCleanup(cls.driver.stop)
        cls.browser = cls.driver.chromium.launch(
            executable_path=os.getenv("CHROMIUM_PATH") or None
        )
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        call_command("seed_demo")
        self.errors = []

    def page(self, *, mobile=False):
        context = self.browser.new_context(
            viewport={"width": 390 if mobile else 1380, "height": 860}
        )
        self.addCleanup(context.close)
        page = context.new_page()
        page.set_default_timeout(8000)
        page.on("pageerror", lambda exc: self.errors.append(str(exc)))
        page.on(
            "response",
            lambda response: (
                self.errors.append(f"{response.status} {response.url}")
                if response.status >= 500
                else None
            ),
        )
        return page

    def login(self, username, *, mobile=False):
        page = self.page(mobile=mobile)
        page.goto(self.live_server_url + "/login/")
        page.locator("[name=username]").fill(username)
        page.locator("[name=password]").fill(
            os.getenv(
                "ADMIN_DEMO_PASSWORD" if username == "admin" else "DEMO_PASSWORD",
                "VendorFlowDemo2026!",
            )
        )
        page.locator("form").filter(has=page.locator("[name=password]")).locator(
            "button"
        ).click()
        page.wait_for_url("**/dashboard/")
        return page

    def capture(self, page, name, selector=None):
        directory = os.getenv("VENDORFLOW_SCREENSHOTS")
        if directory:
            target = Path(directory)
            target.mkdir(parents=True, exist_ok=True)
            surface = page.locator(selector) if selector else page
            surface.screenshot(path=str(target / f"{name}.png"))

    def open_order(self, page, order):
        page.locator(f'a[href="/orders/{order.pk}/"]').first.click()
        page.wait_for_url(f"**/orders/{order.pk}/")

    def test_mobile_pharmacy_wallet_to_delivery_and_review(self):
        buyer = self.login("customer", mobile=True)
        self.assertLessEqual(
            buyer.evaluate("document.documentElement.scrollWidth"), 390
        )
        self.capture(buyer, "customer-mobile")
        product = Product.objects.get(prescription=True)
        add = buyer.locator('form[action="/cart/update/"]').filter(
            has=buyer.locator(f'input[name=product][value="{product.pk}"]')
        )
        add.locator("button").click()
        buyer.locator('a[href="/cart/"]:visible').first.click()
        buyer.locator("[name=address]").fill("Fictional evaluation campus")
        buyer.locator("[name=payment]").select_option("wallet")
        buyer.locator("[name=prescription]").set_input_files(
            str(settings.BASE_DIR / "demo/demo_prescription.pdf")
        )
        self.capture(buyer, "basket-mobile")
        self.capture(buyer, "quote", ".quote")
        buyer.locator('form[action="/checkout/"] button').last.click()
        order = Order.objects.get()
        buyer.wait_for_url(f"**/orders/{order.pk}/")
        self.assertEqual(order.rx_status, "pending")
        self.assertEqual(order.payment, "wallet")

        vendor = self.login("pharmacy")
        self.open_order(vendor, order)
        self.assertEqual(vendor.locator('button[value="confirm"]').count(), 0)
        admin = self.login("admin")
        self.capture(admin, "admin-desktop")
        self.open_order(admin, order)
        self.capture(admin, "review-gate", ".panel:has(.timeline)")
        with admin.expect_download() as downloaded:
            admin.locator(f'a[href="/orders/{order.pk}/prescription/"]').click()
        self.assertTrue(downloaded.value.suggested_filename.endswith(".pdf"))
        admin.locator('button[value="verify"]').click()
        vendor.reload()
        self.capture(vendor, "confirmation", ".panel:has(.timeline)")
        vendor.locator('button[value="confirm"]').click()
        admin.reload()
        admin.locator("[name=courier]").select_option(label="rider")
        self.capture(admin, "assignment", ".panel:has(.timeline)")
        admin.locator('button[value="assign"]').click()

        rider = self.login("rider", mobile=True)
        self.open_order(rider, order)
        rider.locator('button[value="dispatch"]').click()
        self.capture(rider, "on-route", ".panel:has(.timeline)")
        rider.locator('button[value="deliver"]').click()
        buyer.reload()
        expect(buyer.locator("[name=rating]")).to_be_visible()
        buyer.locator("[name=rating]").select_option("5")
        buyer.locator("[name=comment]").fill("Fictional delivery arrived as ordered.")
        buyer.locator("form").filter(has=buyer.locator("[name=rating]")).locator(
            "button"
        ).click()
        order.refresh_from_db()
        self.assertEqual(order.status, "delivered")
        self.assertEqual(order.review.rating, 5)
        self.assertEqual(Ledger.objects.filter(order=order).count(), 2)
        self.capture(buyer, "completed-order")
        vendor.goto(self.live_server_url + "/dashboard/")
        self.capture(vendor, "settlement", "#wallet")
        self.assertEqual(self.errors, [])

    def test_onboard_approve_stock_and_discover(self):
        vendor = self.page()
        vendor.goto(self.live_server_url + "/")
        self.capture(vendor, "home-desktop")
        vendor.locator('a[href="/register/"]:visible').first.click()
        vendor.locator("[name=username]").fill("evaluation_vendor")
        for name in ("password1", "password2"):
            vendor.locator(f"[name={name}]").fill("FictionalVendor!8732")
        vendor.locator("[name=role]").select_option("vendor")
        vendor.locator("[name=store]").fill("Evaluation Market")
        vendor.locator("[name=category]").select_option("grocery")
        vendor.locator("form").filter(has=vendor.locator("[name=username]")).locator(
            "button"
        ).last.click()
        vendor.wait_for_url("**/dashboard/")
        store = Store.objects.get(name="Evaluation Market")
        self.assertFalse(store.approved)
        admin = self.login("admin")
        admin.locator(f'form[action="/store/{store.pk}/approve/"] button').click()
        vendor.reload()
        product = Product.objects.get(name="Fresh apples")
        listing = vendor.locator('form[action="/inventory/"]').filter(
            has=vendor.locator("select[name=product]")
        )
        listing.locator("select").select_option(str(product.pk))
        listing.locator("[name=quantity]").fill("17")
        listing.locator("[name=price]").fill("129.50")
        listing.locator("button").click()
        self.assertEqual(Stock.objects.get(store=store, product=product).quantity, 17)
        customer = self.login("customer")
        customer.locator("[name=q]").fill(product.name)
        customer.locator("form").filter(has=customer.locator("[name=q]")).locator(
            "button"
        ).last.click()
        expect(customer.get_by_text("129.50", exact=False).first).to_be_visible()
        self.assertEqual(self.errors, [])



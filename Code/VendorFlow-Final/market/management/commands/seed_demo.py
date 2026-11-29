import os
from decimal import Decimal
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.models import User
from django.db import transaction
from market.models import Profile, Store, Product, Stock, Ledger


class Command(BaseCommand):
    help = "Create fictional demonstration accounts and catalogue. Idempotent; never reset existing balances or stock."

    @transaction.atomic
    def handle(self, *args, **kwargs):
        local_password = "VendorFlowDemo2026!"
        password = os.getenv("DEMO_PASSWORD", local_password)
        admin_password = os.getenv("ADMIN_DEMO_PASSWORD", password)
        if not settings.ALLOW_LOCAL_DEMO_CREDENTIALS:
            if (
                password == admin_password
                or local_password in (password, admin_password)
                or min(len(password), len(admin_password)) < 16
            ):
                raise CommandError(
                    "Hosted demo accounts require distinct, private DEMO_PASSWORD "
                    "and ADMIN_DEMO_PASSWORD values of at least 16 characters."
                )

        def account(name, role, staff=False):
            user, created = User.objects.get_or_create(
                username=name, defaults={"is_staff": staff, "first_name": name.title()}
            )
            if not created:
                if not settings.ALLOW_LOCAL_DEMO_CREDENTIALS and user.check_password(local_password):
                    raise CommandError(f"Rotate the local demo password for {name} before hosting.")
                # A pre-existing username can belong to a registered customer or vendor.
                return None
            user.set_password(admin_password if staff else password)
            user.save(update_fields=["password"])
            opening_balance = Decimal("1500") if role == "customer" and not staff else Decimal("0")
            Profile.objects.create(user=user, role=role, balance=opening_balance)
            if opening_balance:
                Ledger.objects.create(user=user, amount=opening_balance, reason="Demo promotional credits")
            return user

        account("customer", "customer")
        account("admin", "customer", True)
        account("rider", "delivery")
        account("rider2", "delivery")
        stores = []
        for name, label, cat, lat, lon, rel in [
            ("vendor", "Green Basket", "grocery", 30.352, 76.371, 4.8),
            ("vendor2", "Daily Essentials", "grocery", 30.367, 76.38, 4.5),
            ("pharmacy", "CarePoint Pharmacy", "pharmacy", 30.354, 76.375, 4.7),
        ]:
            u = account(name, "vendor")
            if u is None:
                stores.append(None)
                continue
            s, _ = Store.objects.get_or_create(
                owner=u,
                defaults=dict(
                    name=label,
                    category=cat,
                    latitude=lat,
                    longitude=lon,
                    reliability=rel,
                    approved=True,
                ),
            )
            stores.append(s)
        for name, cat, unit, icon, price, rx in [
            ("Fresh apples", "grocery", "1 kg", "🍎", 140, False),
            ("Bananas", "grocery", "1 dozen", "🍌", 60, False),
            ("Toned milk", "grocery", "500 ml", "🥛", 30, False),
            ("Whole wheat flour", "grocery", "1 kg", "🌾", 55, False),
            ("Basmati rice", "grocery", "1 kg", "🍚", 120, False),
            ("Tomatoes", "grocery", "1 kg", "🍅", 45, False),
            ("Eggs", "grocery", "6 pieces", "🥚", 65, False),
            ("Potatoes", "grocery", "1 kg", "🥔", 35, False),
            ("Bandage", "pharmacy", "1 roll", "🩹", 40, False),
            ("Digital thermometer", "pharmacy", "1 piece", "🌡️", 199, False),
            ("Prescription demo item", "pharmacy", "Fictional pack", "💊", 85, True),
        ]:
            p, _ = Product.objects.get_or_create(
                name=name,
                defaults=dict(category=cat, unit=unit, icon=icon, prescription=rx),
            )
            for i, s in enumerate(stores):
                if s is not None and s.category == cat:
                    Stock.objects.get_or_create(
                        store=s,
                        product=p,
                        defaults={"price": price + i * 3, "quantity": 35 + i * 10},
                    )
        self.stdout.write(self.style.SUCCESS("Demo accounts and catalogue ready"))

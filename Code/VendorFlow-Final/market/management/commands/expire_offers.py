import time
from django.core.management.base import BaseCommand
from django.db import close_old_connections
from django.utils import timezone
from market.models import Order
from market.services import expire_offer


class Command(BaseCommand):
    help = "Process expired store and courier offers. Run with --watch in the web container."

    def add_arguments(self, parser):
        parser.add_argument("--watch", action="store_true")

    def handle(self, *args, **options):
        while True:
            close_old_connections()
            for pk in Order.objects.filter(offer_expires__lte=timezone.now()).values_list("pk", flat=True):
                expire_offer(pk)
            if not options["watch"]:
                return
            time.sleep(10)

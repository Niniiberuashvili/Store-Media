from django.core.management.base import BaseCommand
from django.db.models import F
from content.models import Model


class Command(BaseCommand):
    help = "Update product prices by percentage"

    def add_arguments(self, parser):
        parser.add_argument("--category", type=str, required=True)
        parser.add_argument("--percent", type=float, required=True)

    def handle(self, *args, **options):
        percent = options["percent"]
        multiplier = 1 + (percent / 100)

        updated = Model.objects.filter(
            category__name=options["category"]
        ).update(price=F("price") * multiplier)

        self.stdout.write(self.style.SUCCESS(f"Updated {updated} products"))
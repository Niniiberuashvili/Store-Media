import csv
import json
from collections import defaultdict
from django.core.management.base import BaseCommand
from content.models import Model


class Command(BaseCommand):
    help = "Export models grouped by category"

    def add_arguments(self, parser):
        parser.add_argument("--format", choices=["csv", "json"], required=True)
        parser.add_argument("--category", type=str)

    def handle(self, *args, **options):
        queryset = Model.objects.select_related("category")

        if options["category"]:
            queryset = queryset.filter(category__name=options["category"])

        grouped = defaultdict(list)

        for obj in queryset:
            grouped[obj.category.name].append({
                "id": obj.id,
                "name": obj.name,
                "price": float(obj.price),
                "description": obj.description,
            })

        filename = f"catalog.{options['format']}"

        if options["format"] == "csv":
            with open(filename, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["Category", "ID", "Name", "Price", "Description"])
                for category, items in grouped.items():
                    for item in items:
                        writer.writerow([
                            category,
                            item["id"],
                            item["name"],
                            item["price"],
                            item["description"],
                        ])
        else:
            with open(filename, "w", encoding="utf-8") as f:
                json.dump(grouped, f, indent=4)

        self.stdout.write(self.style.SUCCESS("Export successful"))
from django.core.management.base import BaseCommand
from django.db.models import Count, Avg, Min, Max
from content.models import Model, Category


class Command(BaseCommand):
    help = "Print catalog summary report"

    def add_arguments(self, parser):
        parser.add_argument("--category", type=str)

    def handle(self, *args, **options):
        categories = Category.objects.all()

        if options["category"]:
            categories = categories.filter(name=options["category"])

        for category in categories:
            products = Model.objects.filter(category=category)

            stats = products.aggregate(
                count=Count("id"),
                avg_price=Avg("price"),
                min_price=Min("price"),
                max_price=Max("price"),
            )

            no_image = products.filter(image__isnull=True).count()

            self.stdout.write(self.style.SUCCESS(f"\nCategory: {category.name}"))
            self.stdout.write(f"Count: {stats['count']}")
            self.stdout.write(f"Average Price: {stats['avg_price']}")
            self.stdout.write(f"Min Price: {stats['min_price']}")
            self.stdout.write(f"Max Price: {stats['max_price']}")
            self.stdout.write(self.style.WARNING(f"No image: {no_image}"))
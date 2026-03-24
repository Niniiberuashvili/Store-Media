from django.core.management.base import BaseCommand
from content.models import Model, Category
from content.serializers import ModelCreateSerializer
import json
import os

FILE_PATH = os.path.join(os.path.dirname(__file__), "data", "model.jsonl")


def _parse_jsonl(path):
    data = []
    with open(path, 'r') as file:
        for line in file:
            try:
                data.append(json.loads(line))
            except json.JSONDecodeError as e:
                print(f"error parsing jsonl: {str(e)}")
    return data


class Command(BaseCommand):
    help = "This command will populate database with Models"

    def add_arguments(self, parser):
        parser.add_argument("--seed", action="store_true")
        parser.add_argument("--delete", action="store_true")

    def handle(self, *args, **kwargs):

        if kwargs['delete']:
            Model.objects.all().delete()
            return

        models_data = _parse_jsonl(FILE_PATH)

        serializer = ModelCreateSerializer(data=models_data, many=True)
        if not serializer.is_valid():
            self.stderr.write(str(serializer.errors))
            return

        validated_data = serializer.validated_data

        models_to_create = []

        for item in validated_data:
            category = Category.objects.get(name=item["category_name"])

            models_to_create.append(
                Model(
                    name=item["name"],
                    description=item["description"],
                    price=item["price"],
                    category=category,
                )
            )

        Model.objects.bulk_create(models_to_create)

        self.stdout.write(
            self.style.SUCCESS(f"Created {len(models_to_create)} models")
        )
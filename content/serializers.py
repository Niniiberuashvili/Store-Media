from rest_framework import serializers
from .models import Category, Model


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "description", "icon"]


class ModelSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    category_name = serializers.CharField(write_only=True)

    class Meta:
        model = Model
        fields = [
            "id",
            "name",
            "description",
            "price",
            "category",
            "category_name",
            "image",
        ]

    def create(self, validated_data):
        category_name = validated_data.pop("category_name")
        category = Category.objects.get(name=category_name)
        validated_data["category"] = category
        return Model.objects.create(**validated_data)

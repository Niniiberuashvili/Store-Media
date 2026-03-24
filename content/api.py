from ninja import Router, Schema
from .models import Category, Model
from .auth import TokenAuth
from ninja import File
from ninja.files import UploadedFile

router = Router()


class CategoryOut(Schema):
    id: int
    name: str
    description: str
    icon: str | None = None


class CategoryIn(Schema):
    name: str
    description: str
    icon: str | None = None


class ModelOut(Schema):
    id: int
    name: str
    description: str
    price: float
    category: CategoryOut
    image: str | None = None


class ModelIn(Schema):
    name: str
    description: str
    price: float
    category: str
    image: str | None = None


@router.get("categories", response=list[CategoryOut])
def get_categories(request, contain: str = None):

    categories = Category.objects.all()

    if contain is not None:
        categories = categories.filter(name__icontains=contain)

    return categories


@router.get("models", response=list[ModelOut])
def get_models(request, min_price: int = None, max_price: int = None, category: str = None):

    models = Model.objects.all()

    if min_price is not None:
        models = models.filter(price__gte=min_price)

    if max_price is not None:
        models = models.filter(price__lte=max_price)

    if category is not None:
        models = models.filter(category__name=category)

    return models


@router.post("/categories")
def create_category(
    request,
    name: str,
    description: str,
    icon: UploadedFile = File(None),
):
    category = Category.objects.create(
        name=name,
        description=description,
        icon=icon
    )
    return category.to_json()

@router.post("/models")
def create_model(
    request,
    name: str,
    description: str,
    price: float,
    category_id: int,
    image: UploadedFile = File(None),
):
    category = Category.objects.get(id=category_id)

    model = Model.objects.create(
        name=name,
        description=description,
        price=price,
        category=category,
        image=image
    )
    return model.to_json()
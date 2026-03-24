from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
from django.core.exceptions import ValidationError


# Create your models here.
class Category(models.Model):
    name=models.CharField(max_length=100)
    description=models.TextField()
    icon=models.ImageField(upload_to='category/', null=True,blank=True)
    
    class Meta:
        ordering=['name']
    
    def __str__(self):
        return f"{self.name}"
    
    def to_json(self):
        return {
            'id':self.id,
            'name':self.name,
            'description':self.description,
            'icon':self.icon.url if self.icon else None,
        }

    
class Model(models.Model):
    name=models.CharField(max_length=100)
    description=models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    category=models.ForeignKey(Category, on_delete=models.CASCADE)
    image=models.ImageField(upload_to='model/', null=True, blank=True)

    class Meta:
        ordering=['name', 'price']

    def __str__(self):
        return f"{self.name}"
    
    def to_json(self):
        return{
            'id':self.id,
            'name':self.name,
            'description':self.description,
            'price': float(self.price),
            'category':self.category.to_json(),
            'image':self.image.url if self.image else None,
        }
    

class UserManager(BaseUserManager):
    def create_user(self, email, username, role, password=None, **extra_fields):
        if not email:
            raise ValueError("Users must have an email")
        email = self.normalize_email(email)
        user = self.model(email=email, username=username, role=role, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, username, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        return self.create_user(email, username, role='client', password=password)

    def freelancers(self):
        return self.filter(role='freelancer')

    def clients(self):
        return self.filter(role='client')


class User(AbstractBaseUser, PermissionsMixin):
    ROLE_CHOICES = (('client', 'Client'), ('freelancer', 'Freelancer'))

    email = models.EmailField(unique=True)
    username = models.CharField(max_length=30, unique=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    bio = models.TextField(blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    is_verified = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(auto_now_add=True)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'role']

    def save(self, *args, **kwargs):
        self.email = self.email.lower()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.email} ({self.role})"

    @property
    def is_freelancer(self):
        return self.role == 'freelancer'

    @property
    def is_client(self):
        return self.role == 'client'

    def verify(self):
        self.is_verified = True
        self.save()


class FreelancerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    hourly_rate = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    skills = models.CharField(max_length=200, blank=True)
    experience_years = models.PositiveIntegerField(default=0)

    def clean(self):
        if self.user.role != 'freelancer':
            raise ValidationError("User must be a freelancer")

    def __str__(self):
        return f"{self.user.email}"


class ClientProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    company_name = models.CharField(max_length=200, blank=True)
    website = models.URLField(blank=True)

    def clean(self):
        if self.user.role != 'client':
            raise ValidationError("User must be a client")

    def __str__(self):
        return f"{self.user.email}"

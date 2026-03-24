from django.contrib import admin
from .models import Category, Model, User, FreelancerProfile, ClientProfile
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html



class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'icon_preview']
    fields = ['name', 'description', 'icon', 'icon_preview']
    readonly_fields = ['icon_preview']

    def icon_preview(self, obj):
        if obj.icon:
            return format_html('<img src="{}" width="100" />', obj.icon.url)
        return "No Image"


@admin.register(Model)
class ModelAdmin(admin.ModelAdmin):
    list_display = ['name', 'price', 'category', 'image_preview']
    list_filter = ['name', 'category', 'price']
    search_fields = ['name', 'description']
    fields = ['name', 'description', 'price', 'category', 'image', 'image_preview']
    readonly_fields = ['image_preview']

    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="height: 60px;" />', obj.image.url)
        return "No Image"



@admin.action(description="Mark selected users as verified")
def make_verified(modeladmin, request, queryset):
    queryset.update(is_verified=True)


class UserAdmin(BaseUserAdmin):
    list_display = ('email', 'username', 'role', 'is_verified', 'is_staff')
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Info', {'fields': ('username', 'role', 'bio', 'avatar')}),
        ('Permissions', {'fields': ('is_staff', 'is_superuser', 'is_verified')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'username', 'role', 'password1', 'password2')
        }),
    )
    actions = [make_verified]


admin.site.register(Category, CategoryAdmin)
admin.site.register(User, UserAdmin)
admin.site.register(FreelancerProfile)
admin.site.register(ClientProfile)
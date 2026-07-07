from django.contrib import admin
from django.utils.safestring import mark_safe
from .models import User, Profile

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("id", "fname", "lname", "email", "phone", "age", "country", "city", "password")
    list_display_links = ("id", "fname", "lname")
    search_fields = ("fname", "lname", "email", "phone", "id")
    list_filter = ("country", "city")
    list_per_page = 20

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("id", "bio", "get_avatar")
    search_fields = ("bio__fname", "bio__lname")

    def get_avatar(self, obj):
        if obj.avatar:
            return mark_safe(f"<img src='{obj.avatar.url}' width: '50' style='border-radius: 50%'/>")
        return "Нет аватарки"
    
    get_avatar.short_description = "Аватар"
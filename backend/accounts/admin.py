# admin.py — show our two tables in Django's own admin site
# (http://127.0.0.1:8000/django-admin/, login as superadmin).
# Useful for checking what phpMyAdmin also shows.

from django.contrib import admin

from .models import ContactMessage, Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "phone", "city")
    list_filter = ("role",)
    search_fields = ("user__username", "user__email")


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("subject", "name", "email", "is_read", "created_at")
    list_filter = ("is_read",)
    search_fields = ("name", "email", "subject", "message")

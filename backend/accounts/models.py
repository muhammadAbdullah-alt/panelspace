# models.py — the extra tables this website needs.
#
# Django already gives us a User table (auth_user) with username,
# email and a safely hashed password. We do NOT rebuild that.
# We add two tables of our own:
#
#   Profile        -> one row per user, holding the ROLE
#                     (user / admin / superadmin) + phone + city.
#   ContactMessage -> messages sent from the Contact page.
#
# In phpMyAdmin (database "fullstack") you will see these as
# accounts_profile and accounts_contactmessage after migrate.

from django.conf import settings
from django.db import models


class Profile(models.Model):
    ROLE_USER = "user"
    ROLE_ADMIN = "admin"
    ROLE_SUPERADMIN = "superadmin"
    ROLE_CHOICES = [
        (ROLE_USER, "User"),
        (ROLE_ADMIN, "Admin"),
        (ROLE_SUPERADMIN, "Superadmin"),
    ]

    # OneToOne: every User has exactly one Profile, and deleting
    # the user deletes the profile too (CASCADE).
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    role = models.CharField(
        max_length=20, choices=ROLE_CHOICES, default=ROLE_USER
    )
    phone = models.CharField(max_length=30, blank=True)
    city = models.CharField(max_length=80, blank=True)

    def __str__(self):
        return f"{self.user.username} ({self.role})"


class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=150)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]  # newest first

    def __str__(self):
        return f"{self.subject} — from {self.name}"

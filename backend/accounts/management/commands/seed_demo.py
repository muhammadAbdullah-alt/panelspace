# seed_demo.py — create one demo account of each role so you can
# test all three panels immediately:
#
#   python manage.py seed_demo
#
#   superadmin / Super@123   -> /superadmin/login
#   admin      / Admin@123   -> /admin/login
#   ali        / User@1234   -> /login
#   sara       / User@1234   -> /login
#
# These passwords are for LOCAL class demo only. In production
# (DEBUG=false) they are NOT used: each password comes from an
# environment variable (DEMO_SUPERADMIN_PASSWORD etc., generated
# by Render, visible only in the owner's dashboard), so the
# public repo never reveals a live login. Running the command
# twice is safe: existing accounts are left alone.

import os

from django.conf import settings
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from accounts.models import ContactMessage, Profile
from accounts.views import sync_flags

def demo_password(env_name, local_default):
    value = os.environ.get(env_name)
    if value:
        return value
    if settings.DEBUG:
        return local_default
    raise RuntimeError(
        f"{env_name} environment variable is required in production; "
        "refusing to seed a publicly known demo password."
    )


DEMO = [
    # username, email, env var, local-only password, role, first, last, phone, city
    ("superadmin", "superadmin@example.com", "DEMO_SUPERADMIN_PASSWORD",
     "Super@123", Profile.ROLE_SUPERADMIN, "Super", "Admin",
     "0300-0000001", "Lahore"),
    ("admin", "admin@example.com", "DEMO_ADMIN_PASSWORD",
     "Admin@123", Profile.ROLE_ADMIN, "Site", "Admin",
     "0300-0000002", "Lahore"),
    ("ali", "ali@example.com", "DEMO_USER_PASSWORD",
     "User@1234", Profile.ROLE_USER, "Ali", "Khan",
     "0300-0000003", "Karachi"),
    ("sara", "sara@example.com", "DEMO_USER_PASSWORD",
     "User@1234", Profile.ROLE_USER, "Sara", "Ahmed",
     "0300-0000004", "Islamabad"),
]


class Command(BaseCommand):
    help = "Create demo superadmin/admin/user accounts for testing."

    def handle(self, *args, **options):
        for (username, email, env_name, local_pw, role,
             first, last, phone, city) in DEMO:
            password = demo_password(env_name, local_pw)
            user, created = User.objects.get_or_create(
                username=username,
                defaults={"email": email, "first_name": first,
                          "last_name": last},
            )
            if created:
                user.set_password(password)
                sync_flags(user, role)
                user.save()
                Profile.objects.create(
                    user=user, role=role, phone=phone, city=city
                )
                # Never print the password: production logs must
                # not become a place credentials can leak from.
                self.stdout.write(self.style.SUCCESS(
                    f"created {role}: {username}"))
            else:
                self.stdout.write(f"exists, skipped: {username}")

        if not ContactMessage.objects.exists():
            ContactMessage.objects.create(
                name="Demo Visitor",
                email="visitor@example.com",
                subject="Hello from the contact page",
                message="This sample message shows in the admin panels.",
            )
            self.stdout.write("created 1 sample contact message")

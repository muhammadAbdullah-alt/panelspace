# tests.py — automatic checks of the permission matrix.
# Run:  DB_ENGINE=sqlite python manage.py test
# Every rule from the project brief has one test here, so if a
# future change breaks a rule, a test fails and tells you.

from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from .models import Profile


def make_user(username, role):
    user = User.objects.create_user(
        username=username,
        email=f"{username}@example.com",
        password="Test@12345",
    )
    Profile.objects.create(user=user, role=role)
    return user


class RolePermissionTests(APITestCase):
    def setUp(self):
        self.superadmin = make_user("boss", Profile.ROLE_SUPERADMIN)
        self.admin = make_user("manager", Profile.ROLE_ADMIN)
        self.admin2 = make_user("manager2", Profile.ROLE_ADMIN)
        self.user = make_user("ali", Profile.ROLE_USER)
        self.user2 = make_user("sara", Profile.ROLE_USER)

    def auth(self, user):
        token, _ = Token.objects.get_or_create(user=user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")

    # --- registration & login portals ---

    def test_register_always_creates_normal_user(self):
        # Even if React sends role=superadmin, it must be ignored.
        res = self.client.post("/api/register/", {
            "username": "newbie", "email": "newbie@example.com",
            "password": "Test@12345", "role": "superadmin",
        }, format="json")
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.data["user"]["role"], "user")

    def test_login_portal_must_match_role(self):
        # Admin account through the USER portal -> refused.
        res = self.client.post("/api/login/", {
            "username": "manager", "password": "Test@12345",
            "portal": "user",
        }, format="json")
        self.assertEqual(res.status_code, 403)
        # Same account through the ADMIN portal -> allowed + token.
        res = self.client.post("/api/login/", {
            "username": "manager", "password": "Test@12345",
            "portal": "admin",
        }, format="json")
        self.assertEqual(res.status_code, 200)
        self.assertIn("token", res.data)
        self.assertEqual(res.data["user"]["role"], "admin")

    def test_user_cannot_enter_admin_portal(self):
        res = self.client.post("/api/login/", {
            "username": "ali", "password": "Test@12345", "portal": "admin",
        }, format="json")
        self.assertEqual(res.status_code, 403)

    # --- who sees whom ---

    def test_superadmin_sees_everyone(self):
        self.auth(self.superadmin)
        res = self.client.get("/api/users/")
        self.assertEqual(len(res.data), 5)

    def test_admin_sees_only_users(self):
        self.auth(self.admin)
        res = self.client.get("/api/users/")
        roles = {u["role"] for u in res.data}
        self.assertEqual(roles, {"user"})
        self.assertEqual(len(res.data), 2)

    def test_user_sees_only_himself(self):
        self.auth(self.user)
        res = self.client.get("/api/users/")
        self.assertEqual([u["username"] for u in res.data], ["ali"])

    # --- who can edit / delete whom ---

    def test_admin_can_edit_and_delete_user(self):
        self.auth(self.admin)
        res = self.client.patch(
            f"/api/users/{self.user.id}/", {"city": "Multan"}, format="json")
        self.assertEqual(res.status_code, 200)
        res = self.client.delete(f"/api/users/{self.user2.id}/")
        self.assertEqual(res.status_code, 200)

    def test_admin_cannot_touch_admin_or_superadmin(self):
        self.auth(self.admin)
        for target in (self.admin2, self.superadmin):
            res = self.client.patch(
                f"/api/users/{target.id}/", {"city": "X"}, format="json")
            self.assertEqual(res.status_code, 403)
            res = self.client.delete(f"/api/users/{target.id}/")
            self.assertEqual(res.status_code, 403)

    def test_superadmin_can_edit_admin_and_change_role(self):
        self.auth(self.superadmin)
        res = self.client.patch(
            f"/api/users/{self.user.id}/", {"role": "admin"}, format="json")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data["user"]["role"], "admin")
        res = self.client.delete(f"/api/users/{self.admin2.id}/")
        self.assertEqual(res.status_code, 200)

    def test_user_can_edit_only_himself(self):
        self.auth(self.user)
        res = self.client.patch(
            "/api/me/", {"city": "Faisalabad"}, format="json")
        self.assertEqual(res.status_code, 200)
        res = self.client.patch(
            f"/api/users/{self.user2.id}/", {"city": "X"}, format="json")
        self.assertEqual(res.status_code, 403)
        res = self.client.delete(f"/api/users/{self.user2.id}/")
        self.assertEqual(res.status_code, 403)

    def test_admin_cannot_create_admin_but_superadmin_can(self):
        self.auth(self.admin)
        res = self.client.post("/api/users/", {
            "username": "newadmin", "email": "na@example.com",
            "password": "Test@12345", "role": "admin",
        }, format="json")
        self.assertEqual(res.status_code, 403)

        self.auth(self.superadmin)
        res = self.client.post("/api/users/", {
            "username": "newadmin", "email": "na@example.com",
            "password": "Test@12345", "role": "admin",
        }, format="json")
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.data["user"]["role"], "admin")

    def test_no_token_no_access(self):
        self.client.credentials()
        self.assertEqual(self.client.get("/api/users/").status_code, 401)
        self.assertEqual(self.client.get("/api/me/").status_code, 401)

    # --- contact page ---

    def test_contact_message_flow(self):
        res = self.client.post("/api/contact/", {
            "name": "Visitor", "email": "v@example.com",
            "subject": "Hi", "message": "Hello there",
        }, format="json")
        self.assertEqual(res.status_code, 201)

        self.auth(self.user)  # normal user cannot read messages
        self.assertEqual(
            self.client.get("/api/contact-messages/").status_code, 403)

        self.auth(self.admin)  # admin can
        res = self.client.get("/api/contact-messages/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(res.data), 1)

# views.py — the whole API of this website.
#
# React (port 5173) sends JSON here, Django checks WHO is asking
# and WHAT their role allows, then reads/writes MySQL and replies
# with JSON. The permission rules live HERE, on the server —
# hiding a button in React is never real security.
#
# Permission matrix (the heart of this project):
#   superadmin -> can see / edit / delete admins AND users,
#                 can change roles, can create admins.
#   admin      -> can see / edit / delete ONLY normal users.
#                 Cannot touch another admin or a superadmin.
#   user       -> can see / edit / delete ONLY himself.
#
# Login uses a token: after login Django gives React a random
# token string; React sends it back on every request as
#   Authorization: Token <token>
# so Django knows who is calling. Logout deletes the token.

from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from .models import ContactMessage, Profile

ROLES = [Profile.ROLE_USER, Profile.ROLE_ADMIN, Profile.ROLE_SUPERADMIN]


# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------

def get_profile(user):
    """Return the user's Profile, creating it if it is missing.

    Old users (created before this table existed) get a role from
    their Django flags: superuser -> superadmin, staff -> admin.
    """
    profile, _ = Profile.objects.get_or_create(user=user)
    if profile.role == Profile.ROLE_USER and (user.is_superuser or user.is_staff):
        profile.role = (
            Profile.ROLE_SUPERADMIN if user.is_superuser else Profile.ROLE_ADMIN
        )
        profile.save(update_fields=["role"])
    return profile


def get_role(user):
    return get_profile(user).role


def user_payload(user):
    """The JSON shape React receives for one account."""
    profile = get_profile(user)
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "phone": profile.phone,
        "city": profile.city,
        "role": profile.role,
        "is_active": user.is_active,
        "date_joined": user.date_joined.strftime("%Y-%m-%d"),
    }


def can_manage(actor, target):
    """Can `actor` edit/delete `target`? The one rule everything uses."""
    if actor.id == target.id:
        return True  # everyone can manage himself
    actor_role = get_role(actor)
    target_role = get_role(target)
    if actor_role == Profile.ROLE_SUPERADMIN:
        return True  # superadmin manages admins and users
    if actor_role == Profile.ROLE_ADMIN:
        return target_role == Profile.ROLE_USER  # admin manages users only
    return False


def visible_users(actor):
    """Which accounts appear in actor's panel list?"""
    role = get_role(actor)
    qs = User.objects.select_related("profile").order_by("id")
    if role == Profile.ROLE_SUPERADMIN:
        return qs  # everyone
    if role == Profile.ROLE_ADMIN:
        return qs.filter(profile__role=Profile.ROLE_USER)  # users only
    return qs.filter(id=actor.id)  # user sees only himself


def sync_flags(user, role):
    """Keep Django's is_staff / is_superuser in step with the role,
    so the Django admin site (/django-admin/) agrees with our panels."""
    user.is_staff = role in (Profile.ROLE_ADMIN, Profile.ROLE_SUPERADMIN)
    user.is_superuser = role == Profile.ROLE_SUPERADMIN


def create_account(data, role):
    """Validate + create a User and Profile. Returns (user, error)."""
    username = (data.get("username") or "").strip()
    email = (data.get("email") or "").strip()
    password = data.get("password") or ""

    if not username or not email or not password:
        return None, "Username, email and password are required."
    try:
        validate_email(email)
    except ValidationError:
        return None, "Enter a valid email address."
    if User.objects.filter(username=username).exists():
        return None, "Username already exists."
    if User.objects.filter(email=email).exists():
        return None, "Email already registered."
    try:
        validate_password(password)
    except ValidationError as error:
        return None, " ".join(error.messages)

    user = User.objects.create_user(
        username=username,
        email=email,
        password=password,
        first_name=(data.get("first_name") or "").strip(),
        last_name=(data.get("last_name") or "").strip(),
    )
    sync_flags(user, role)
    user.save(update_fields=["is_staff", "is_superuser"])
    Profile.objects.create(
        user=user,
        role=role,
        phone=(data.get("phone") or "").strip(),
        city=(data.get("city") or "").strip(),
    )
    return user, None


def apply_updates(actor, target, data):
    """Apply an edit to `target`. Returns an error string or None.

    Role changes are superadmin-only, and nobody can demote or
    deactivate himself by accident (that would lock him out).
    """
    profile = get_profile(target)

    if "role" in data and data["role"] != profile.role:
        if get_role(actor) != Profile.ROLE_SUPERADMIN:
            return "Only a superadmin can change roles."
        if data["role"] not in ROLES:
            return "Invalid role."
        if actor.id == target.id:
            return "You cannot change your own role."
        profile.role = data["role"]
        sync_flags(target, profile.role)

    if "is_active" in data:
        if actor.id == target.id and not data["is_active"]:
            return "You cannot deactivate your own account."
        if get_role(actor) == Profile.ROLE_USER and actor.id != target.id:
            return "You can only edit your own account."
        target.is_active = bool(data["is_active"])

    username = (data.get("username") or target.username).strip()
    email = (data.get("email") or target.email).strip()
    if not username or not email:
        return "Username and email cannot be empty."
    try:
        validate_email(email)
    except ValidationError:
        return "Enter a valid email address."
    if User.objects.filter(username=username).exclude(id=target.id).exists():
        return "Username already exists."
    if User.objects.filter(email=email).exclude(id=target.id).exists():
        return "Email already registered."

    target.username = username
    target.email = email
    if "first_name" in data:
        target.first_name = (data["first_name"] or "").strip()
    if "last_name" in data:
        target.last_name = (data["last_name"] or "").strip()
    if "phone" in data:
        profile.phone = (data["phone"] or "").strip()
    if "city" in data:
        profile.city = (data["city"] or "").strip()

    target.save()
    profile.save()
    return None


# ------------------------------------------------------------------
# Public endpoints (no login needed)
# ------------------------------------------------------------------

@api_view(["POST"])
@permission_classes([AllowAny])
def register(request):
    """POST /api/register/ — public sign-up.

    SECURITY: the role is forced to "user" here. Whatever React
    sends, nobody can register himself as admin. Admins are only
    created by a superadmin from inside his panel.
    """
    user, error = create_account(request.data, Profile.ROLE_USER)
    if error:
        return Response({"error": error}, status=400)
    return Response(
        {"message": "Account created. Please log in.", "user": user_payload(user)},
        status=201,
    )


@api_view(["POST"])
@permission_classes([AllowAny])
def login(request):
    """POST /api/login/  { username, password, portal }

    There are three login pages (user / admin / superadmin).
    `portal` says which page was used, and the account's role must
    match it — an admin account cannot log in through the user
    page, and a user cannot enter through the admin page.
    """
    username = (request.data.get("username") or "").strip()
    password = request.data.get("password") or ""
    portal = request.data.get("portal") or Profile.ROLE_USER

    if not username or not password:
        return Response(
            {"error": "Username and password are required."}, status=400
        )
    if portal not in ROLES:
        return Response({"error": "Invalid login portal."}, status=400)

    user = authenticate(username=username, password=password)
    if user is None:
        return Response(
            {"error": "Invalid username or password."}, status=400
        )
    if not user.is_active:
        return Response(
            {"error": "This account is deactivated. Contact an admin."},
            status=403,
        )

    role = get_role(user)
    if role != portal:
        return Response(
            {
                "error": (
                    f"This is a {role} account. Please use the "
                    f"{role} login page."
                )
            },
            status=403,
        )

    token, _ = Token.objects.get_or_create(user=user)
    return Response(
        {
            "message": f"Welcome back, {user.username}.",
            "token": token.key,
            "user": user_payload(user),
        }
    )


@api_view(["POST"])
@permission_classes([AllowAny])
def contact(request):
    """POST /api/contact/ — save a Contact page message."""
    name = (request.data.get("name") or "").strip()
    email = (request.data.get("email") or "").strip()
    subject = (request.data.get("subject") or "").strip()
    message = (request.data.get("message") or "").strip()
    if not name or not email or not subject or not message:
        return Response({"error": "All fields are required."}, status=400)
    try:
        validate_email(email)
    except ValidationError:
        return Response({"error": "Enter a valid email address."}, status=400)
    ContactMessage.objects.create(
        name=name, email=email, subject=subject, message=message
    )
    return Response(
        {"message": "Thank you. Your message has been sent."}, status=201
    )


# ------------------------------------------------------------------
# Logged-in endpoints (token required)
# ------------------------------------------------------------------

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def logout(request):
    """POST /api/logout/ — delete the token so it stops working."""
    Token.objects.filter(user=request.user).delete()
    return Response({"message": "Logged out."})


@api_view(["GET", "PATCH", "DELETE"])
@permission_classes([IsAuthenticated])
def me(request):
    """GET/PATCH/DELETE /api/me/ — my own account, any role."""
    if request.method == "GET":
        return Response(user_payload(request.user))
    if request.method == "PATCH":
        error = apply_updates(request.user, request.user, request.data)
        if error:
            return Response({"error": error}, status=400)
        return Response(
            {"message": "Profile updated.", "user": user_payload(request.user)}
        )
    # DELETE — remove my own account (superadmins must hand over first)
    if get_role(request.user) == Profile.ROLE_SUPERADMIN:
        return Response(
            {"error": "A superadmin cannot delete his own account here."},
            status=403,
        )
    request.user.delete()
    return Response({"message": "Your account has been deleted."})


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def change_password(request):
    """POST /api/me/change-password/  { current_password, new_password }"""
    current = request.data.get("current_password") or ""
    new = request.data.get("new_password") or ""
    if not request.user.check_password(current):
        return Response({"error": "Current password is wrong."}, status=400)
    try:
        validate_password(new, user=request.user)
    except ValidationError as error:
        return Response({"error": " ".join(error.messages)}, status=400)
    request.user.set_password(new)
    request.user.save()
    # Old token dies with the old password; issue a fresh one.
    Token.objects.filter(user=request.user).delete()
    token = Token.objects.create(user=request.user)
    return Response({"message": "Password changed.", "token": token.key})


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def users(request):
    """GET  /api/users/ — list accounts my role may see.
    POST /api/users/ — create an account my role may create.
    """
    actor = request.user
    if request.method == "GET":
        return Response([user_payload(u) for u in visible_users(actor)])

    # POST: superadmin may create admin/user, admin may create user.
    role = request.data.get("role") or Profile.ROLE_USER
    actor_role = get_role(actor)
    if role not in ROLES:
        return Response({"error": "Invalid role."}, status=400)
    if actor_role == Profile.ROLE_USER:
        return Response(
            {"error": "Users cannot create accounts."}, status=403
        )
    if actor_role == Profile.ROLE_ADMIN and role != Profile.ROLE_USER:
        return Response(
            {"error": "Admins can only create normal users."}, status=403
        )
    if role == Profile.ROLE_SUPERADMIN and actor_role != Profile.ROLE_SUPERADMIN:
        return Response(
            {"error": "Only a superadmin can create a superadmin."}, status=403
        )
    user, error = create_account(request.data, role)
    if error:
        return Response({"error": error}, status=400)
    return Response(
        {"message": f"{role.capitalize()} account created.",
         "user": user_payload(user)},
        status=201,
    )


@api_view(["GET", "PATCH", "DELETE"])
@permission_classes([IsAuthenticated])
def user_detail(request, user_id):
    """GET/PATCH/DELETE /api/users/<id>/ — one account,
    allowed only if can_manage() says yes."""
    actor = request.user
    target = User.objects.filter(id=user_id).first()
    if target is None:
        return Response({"error": "Account not found."}, status=404)
    if not can_manage(actor, target):
        return Response(
            {"error": "Your role cannot manage this account."}, status=403
        )

    if request.method == "GET":
        return Response(user_payload(target))
    if request.method == "PATCH":
        error = apply_updates(actor, target, request.data)
        if error:
            return Response({"error": error}, status=400)
        return Response(
            {"message": "Account updated.", "user": user_payload(target)}
        )
    # DELETE
    if actor.id == target.id:
        return Response(
            {"error": "Use your own profile page to delete yourself."},
            status=400,
        )
    username = target.username
    target.delete()
    return Response({"message": f"Account '{username}' deleted."})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def stats(request):
    """GET /api/stats/ — numbers for the panel dashboard cards.
    Each role gets numbers for the accounts it can see."""
    actor = request.user
    role = get_role(actor)
    data = {"role": role, "visible_accounts": visible_users(actor).count()}
    if role in (Profile.ROLE_ADMIN, Profile.ROLE_SUPERADMIN):
        data["total_users"] = Profile.objects.filter(
            role=Profile.ROLE_USER
        ).count()
        data["contact_messages"] = ContactMessage.objects.count()
        data["unread_messages"] = ContactMessage.objects.filter(
            is_read=False
        ).count()
    if role == Profile.ROLE_SUPERADMIN:
        data["total_admins"] = Profile.objects.filter(
            role=Profile.ROLE_ADMIN
        ).count()
        data["total_superadmins"] = Profile.objects.filter(
            role=Profile.ROLE_SUPERADMIN
        ).count()
    return Response(data)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def contact_messages(request):
    """GET /api/contact-messages/ — admin + superadmin only."""
    if get_role(request.user) == Profile.ROLE_USER:
        return Response(
            {"error": "Only admins can read contact messages."}, status=403
        )
    messages = ContactMessage.objects.all()
    return Response(
        [
            {
                "id": m.id,
                "name": m.name,
                "email": m.email,
                "subject": m.subject,
                "message": m.message,
                "is_read": m.is_read,
                "created_at": m.created_at.strftime("%Y-%m-%d %H:%M"),
            }
            for m in messages
        ]
    )


@api_view(["PATCH", "DELETE"])
@permission_classes([IsAuthenticated])
def contact_message_detail(request, message_id):
    """PATCH (mark read) / DELETE one contact message. Admin+ only."""
    if get_role(request.user) == Profile.ROLE_USER:
        return Response(
            {"error": "Only admins can manage contact messages."}, status=403
        )
    msg = ContactMessage.objects.filter(id=message_id).first()
    if msg is None:
        return Response({"error": "Message not found."}, status=404)
    if request.method == "DELETE":
        msg.delete()
        return Response({"message": "Message deleted."})
    msg.is_read = bool(request.data.get("is_read", True))
    msg.save(update_fields=["is_read"])
    return Response({"message": "Message updated.", "is_read": msg.is_read})

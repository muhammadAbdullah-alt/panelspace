# urls.py — every API address of this website.
# These become http://127.0.0.1:8000/api/<path>
#
# Public:    register/  login/  contact/
# Logged in: logout/  me/  me/change-password/
#            users/  users/<id>/  stats/
#            contact-messages/  contact-messages/<id>/

from django.urls import path

from . import views

urlpatterns = [
    path("register/", views.register),
    path("login/", views.login),
    path("logout/", views.logout),
    path("contact/", views.contact),
    path("me/", views.me),
    path("me/change-password/", views.change_password),
    path("users/", views.users),
    path("users/<int:user_id>/", views.user_detail),
    path("stats/", views.stats),
    path("contact-messages/", views.contact_messages),
    path("contact-messages/<int:message_id>/", views.contact_message_detail),
]

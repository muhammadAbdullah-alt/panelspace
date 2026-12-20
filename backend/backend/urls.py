# urls.py — main URLs of the project.
#
#   /api/...            -> accounts API (register, login, panels)
#   /django-admin/      -> Django's own admin site
#   /admin/login        -> React admin login page (NOT Django admin)
#   /admin/dashboard    -> React admin panel
#   everything else     -> React app (Home, Register, panels, ...)
#
# The two React /admin/... routes are listed BEFORE Django admin,
# otherwise Django would claim /admin/login/ for itself.

from django.contrib import admin
from django.urls import include, path, re_path

from .views import spa_index

urlpatterns = [
    path("api/", include("accounts.urls")),
    re_path(r"^admin/(?:login|dashboard)/?$", spa_index),
    path("django-admin/", admin.site.urls),
    # SPA fallback: any other path is a React Router page.
    re_path(r"^(?!api/|static/).*$", spa_index),
]

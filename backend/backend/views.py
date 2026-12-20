# views.py — serves the built React app in production.
#
# One deployment, one domain: Django answers /api/... and
# /django-admin/... itself, and every other path returns the
# React index.html so React Router can show the right page.
# That is what makes refreshing /superadmin/dashboard work
# instead of giving a Django 404.

from django.conf import settings
from django.http import FileResponse, HttpResponse


def spa_index(request):
    index = settings.FRONTEND_DIST / "index.html"
    if not index.exists():
        return HttpResponse(
            "Frontend build not found. Run: cd frontend && npm run build",
            status=503,
        )
    return FileResponse(open(index, "rb"), content_type="text/html")

"""
Single API mount under /api/ so resource paths include a slash before {pk}.

Using path("api/records", include(router.register(""))) made reverse() produce
/api/records4 instead of /api/records/4 and broke /api/records/4 resolution.
"""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from finance.views.record_views import FinancialRecordViewSet
from users.views.user_views import UserViewSet

router = DefaultRouter(trailing_slash=False)
router.register("records", FinancialRecordViewSet, basename="records")
router.register("users", UserViewSet, basename="users")

urlpatterns = [
    path("auth/", include("users.urls.auth_urls")),
    *router.urls,
]

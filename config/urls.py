from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from django.http import HttpResponse

urlpatterns = [
    path("", lambda request: HttpResponse("Backend is running!!!")),
    path("admin/", admin.site.urls),
    # Auth + records + users under /api/ (see config/api_urls.py).
    path("api/", include("config.api_urls")),
    # Trailing slash after "dashboard" so paths join as /api/dashboard/summary (not /api/dashboardsummary).
    path("api/dashboard/", include("dashboard.urls.dashboard_urls")),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
]

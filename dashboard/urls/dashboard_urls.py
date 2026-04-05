from django.urls import path

from dashboard.views.dashboard_views import DashboardSummaryView

urlpatterns = [
    path("summary", DashboardSummaryView.as_view(), name="dashboard-summary"),
]

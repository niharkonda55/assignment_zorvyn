from rest_framework.response import Response
from rest_framework.views import APIView

from dashboard.serializers.dashboard_serializers import DashboardSummarySerializer
from dashboard.services.summary_service import get_dashboard_summary
from users.permissions.role_permissions import CanViewDashboard


class DashboardSummaryView(APIView):
    permission_classes = [CanViewDashboard]

    def get(self, request):
        summary = get_dashboard_summary()
        serializer = DashboardSummarySerializer(summary)
        return Response(serializer.data)

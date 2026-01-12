from rest_framework.views import APIView
from rest_framework.response import Response
from django_ratelimit.decorators import ratelimit
from django.utils.decorators import method_decorator

class DashboardView(APIView):
    """
    Authenticated/Sensitive endpoint.
    Strict Rate Limit: 10 requests per minute per IP.
    """
    @method_decorator(ratelimit(key='ip', rate='10/m', method='GET', block=True))
    def get(self, request):
        return Response({
            "status": "secure",
            "message": "You have accessed the secure dashboard.",
            "data": [1, 2, 3, 4, 5]
        })

class PublicDataView(APIView):
    """
    Public endpoint.
    Relaxed Rate Limit: 50 requests per minute per IP.
    """
    @method_decorator(ratelimit(key='ip', rate='50/m', method='GET', block=True))
    def get(self, request):
        return Response({
            "status": "public",
            "message": "This is public data available to everyone."
        })
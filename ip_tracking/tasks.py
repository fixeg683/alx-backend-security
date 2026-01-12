from celery import shared_task
from django.utils import timezone
from django.db.models import Count
from datetime import timedelta
from .models import RequestLog, SuspiciousIP

@shared_task
def detect_anomalies():
    """
    Background task to analyze traffic patterns.
    Flags IPs with high request volume or suspicious path access.
    """
    one_hour_ago = timezone.now() - timedelta(hours=1)
    
    # 1. High Traffic Detection (DoS threshold: >100 reqs/hour)
    high_traffic = RequestLog.objects.filter(timestamp__gte=one_hour_ago)\
        .values('ip_address')\
        .annotate(count=Count('id'))\
        .filter(count__gt=100)

    for entry in high_traffic:
        SuspiciousIP.objects.get_or_create(
            ip_address=entry['ip_address'],
            defaults={'reason': f"High Traffic: {entry['count']} req/hr"}
        )

    # 2. Sensitive Path Scanning (e.g., /admin, /env)
    sensitive_paths = ['/admin/', '/.env', '/config.php', '/api/login/']
    scanners = RequestLog.objects.filter(
        timestamp__gte=one_hour_ago,
        path__in=sensitive_paths
    ).values('ip_address').distinct()

    for entry in scanners:
        SuspiciousIP.objects.get_or_create(
            ip_address=entry['ip_address'],
            defaults={'reason': "Scanning sensitive paths"}
        )

    return f"Anomaly check complete. Processed {len(high_traffic)} high-traffic IPs."
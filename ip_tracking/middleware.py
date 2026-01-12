import logging
import requests
from django.conf import settings
from django.core.cache import cache
from django.http import HttpResponseForbidden
from .models import BlockedIP, RequestLog

logger = logging.getLogger(__name__)

class IPTrackingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0].strip()
        return request.META.get('REMOTE_ADDR')

    def get_geolocation(self, ip_address):
        cache_key = f"geo_{ip_address}"
        geo_data = cache.get(cache_key)
        if geo_data:
            return geo_data

        try:
            api_key = getattr(settings, 'IP_GEOLOCATION_API_KEY', None)
            if api_key:
                response = requests.get(
                    f"https://api.ipgeolocation.io/ipgeo?apiKey={api_key}&ip={ip_address}", 
                    timeout=2  # Short timeout to prevent lag
                )
                if response.status_code == 200:
                    data = response.json()
                    geo_data = {
                        'country': data.get('country_name'),
                        'city': data.get('city')
                    }
                    cache.set(cache_key, geo_data, 86400)
                    return geo_data
        except Exception:
            # Fail silently on GeoIP errors
            pass
        
        return {'country': None, 'city': None}

    def __call__(self, request):
        ip_address = self.get_client_ip(request)
        path = request.path

        # 1. Blocking Logic (Critical - Allow crash if DB fails)
        try:
            cache_key = f"blocked_{ip_address}"
            is_blocked = cache.get(cache_key)
            if is_blocked is None:
                is_blocked = BlockedIP.objects.filter(ip_address=ip_address).exists()
                cache.set(cache_key, is_blocked, 300)
            
            if is_blocked:
                return HttpResponseForbidden("Access Denied")
        except Exception as e:
            logger.error(f"Blocking Check Failed: {e}")

        # 2. Get Response
        response = self.get_response(request)

        # 3. Logging Logic (Safe - improper logging shouldn't kill the site)
        # We skip logging for static files and favicon
        if not path.startswith(('/static/', '/favicon.ico', '/admin/')):
            try:
                geo_data = self.get_geolocation(ip_address)
                RequestLog.objects.create(
                    ip_address=ip_address,
                    path=path,
                    method=request.method,
                    country=geo_data.get('country'),
                    city=geo_data.get('city')
                )
            except Exception as e:
                # Log the error to console, but let the user proceed
                logger.error(f"Failed to log request: {e}")

        return response
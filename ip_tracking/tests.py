from django.test import TestCase, RequestFactory
from django.urls import reverse
from django.core.cache import cache
from .models import BlockedIP, RequestLog
from .middleware import IPTrackingMiddleware

class IPTrackingMiddlewareTest(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.middleware = IPTrackingMiddleware(lambda r: None) # Mock get_response
        cache.clear()

    def test_log_request(self):
        """Test that requests are logged."""
        request = self.factory.get('/api/test/')
        # Simulate IP header
        request.META['REMOTE_ADDR'] = '192.168.1.10'
        
        self.middleware(request)
        
        log_entry = RequestLog.objects.first()
        self.assertIsNotNone(log_entry)
        self.assertEqual(log_entry.ip_address, '192.168.1.10')
        self.assertEqual(log_entry.path, '/api/test/')

    def test_block_ip(self):
        """Test that blacklisted IPs receive a 403 Forbidden."""
        blocked_ip = '10.0.0.5'
        BlockedIP.objects.create(ip_address=blocked_ip, reason="Spam")
        
        request = self.factory.get('/api/test/')
        request.META['REMOTE_ADDR'] = blocked_ip
        
        response = self.middleware(request)
        
        # Should return HttpResponseForbidden (status code 403)
        self.assertEqual(response.status_code, 403)

    def test_ip_extraction_proxy(self):
        """Test extracting IP from X-Forwarded-For header."""
        request = self.factory.get('/')
        request.META['HTTP_X_FORWARDED_FOR'] = '203.0.113.1, 192.168.1.1'
        
        ip = self.middleware.get_client_ip(request)
        self.assertEqual(ip, '203.0.113.1')
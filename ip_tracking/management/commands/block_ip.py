from django.core.management.base import BaseCommand
from ip_tracking.models import BlockedIP
from django.core.cache import cache

class Command(BaseCommand):
    help = 'Manually block an IP address'

    def add_arguments(self, parser):
        parser.add_argument('ip', type=str, help='The IP address to block')
        parser.add_argument('--reason', type=str, default='Manual block', help='Reason for blocking')

    def handle(self, *args, **options):
        ip = options['ip']
        reason = options['reason']
        
        obj, created = BlockedIP.objects.get_or_create(
            ip_address=ip,
            defaults={'reason': reason}
        )
        
        # Invalidate cache immediately so middleware picks it up
        cache.delete(f"blocked_{ip}")

        if created:
            self.stdout.write(self.style.SUCCESS(f'Successfully blocked IP: {ip}'))
        else:
            self.stdout.write(self.style.WARNING(f'IP {ip} is already blocked'))
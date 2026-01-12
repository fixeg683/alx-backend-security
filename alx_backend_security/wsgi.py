import os
from django.core.wsgi import get_wsgi_application

# Set the default settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'alx_backend_security.settings')

# This is the entry point used by Gunicorn
application = get_wsgi_application()
from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from django.contrib.auth import views as auth_views
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi

# --- THIS WAS LIKELY MISSING ---
schema_view = get_schema_view(
   openapi.Info(
      title="IP Security API",
      default_version='v1',
      description="API for tracking, logging, and securing IP traffic",
      contact=openapi.Contact(email="admin@alx.com"),
   ),
   public=True,
   permission_classes=(permissions.AllowAny,),
)
# -------------------------------

urlpatterns = [
    # Redirect root URL to Swagger
    path('', RedirectView.as_view(url='/swagger/', permanent=False)),
    
    # Login/Logout support (fixes the "accounts/login" 404 error)
    path('accounts/login/', auth_views.LoginView.as_view(template_name='admin/login.html'), name='login'),
    path('accounts/logout/', auth_views.LogoutView.as_view(), name='logout'),

    path('admin/', admin.site.urls),
    path('api/', include('ip_tracking.urls')),
    
    # Swagger Documentation
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
]

from django.contrib import admin
from django.urls import path, include

from rest_framework.authtoken.views import obtain_auth_token
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
)


@api_view(['GET'])
@permission_classes([AllowAny])
def api_root(request):
    return Response({
        'courts': '/api/courts/',
        'time_slots': '/api/time-slots/',
        'bookings': '/api/bookings/',
        'available_courts': '/api/available-courts/',
        'available_slots': '/api/available-slots/',
        'register': '/api/register/',
        'create_booking': '/api/create-booking/',
        'my_bookings': '/api/my-bookings/',
        'cancel_booking': '/api/cancel-booking/',
        'token': '/api/token/',
        'swagger': '/api/docs/',
    })


urlpatterns = [
    path('admin/', admin.site.urls),

    path('api/', api_root, name='api-root'),

    path('api/', include('booking.urls')),

    path('api/token/', obtain_auth_token, name='api-token'),

    # Swagger Documentation
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),

    path(
        'api/docs/',
        SpectacularSwaggerView.as_view(url_name='schema'),
        name='swagger-ui',
    ),
]

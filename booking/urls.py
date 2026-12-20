
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from . import views


router = DefaultRouter()

router.register('courts', views.CourtViewSet, basename='court')
router.register('time-slots', views.TimeSlotViewSet, basename='time-slot')
router.register('bookings', views.BookingViewSet, basename='booking')


urlpatterns = [
    path('', include(router.urls)),

    path('register/', views.register, name='register'),

    path('available-courts/', views.court_list, name='court-list'),
    path('available-slots/', views.available_slots, name='available-slots'),

    path('create-booking/', views.create_booking, name='create-booking'),
    path('my-bookings/', views.my_bookings, name='my-bookings'),
    path('cancel-booking/<int:booking_id>/', views.cancel_booking, name='cancel-booking'),
]

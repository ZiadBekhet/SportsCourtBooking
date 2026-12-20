
from django.contrib import admin
from .models import Court, TimeSlot, Booking


@admin.register(Court)
class CourtAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'sport_type', 'location', 'price_per_hour', 'is_active')
    list_filter = ('sport_type', 'is_active')
    search_fields = ('name', 'location')


@admin.register(TimeSlot)
class TimeSlotAdmin(admin.ModelAdmin):
    list_display = ('id', 'court', 'slot_date', 'start_time', 'end_time', 'is_available')
    list_filter = ('slot_date', 'is_available')
    search_fields = ('court__name',)


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'slot', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('user__username',)

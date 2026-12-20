
from django.db import models
from django.db.models import Q, F
from django.contrib.auth.models import User


class Court(models.Model):
    name = models.CharField(max_length=100)
    sport_type = models.CharField(max_length=50)
    location = models.CharField(max_length=150)
    price_per_hour = models.DecimalField(max_digits=10, decimal_places=2)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class TimeSlot(models.Model):
    court = models.ForeignKey(
        Court,
        on_delete=models.CASCADE,
        related_name='time_slots'
    )
    slot_date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_available = models.BooleanField(default=True)

    class Meta:
        unique_together = ('court', 'slot_date', 'start_time', 'end_time')
        ordering = ['slot_date', 'start_time']
        constraints = [
            models.CheckConstraint(
                condition=Q(end_time__gt=F('start_time')),
                name='valid_slot_time'
            )
        ]

    def __str__(self):
        return f"{self.court.name} - {self.slot_date}"


class Booking(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Cancelled', 'Cancelled'),
        ('Completed', 'Completed'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='bookings'
    )
    slot = models.ForeignKey(
        TimeSlot,
        on_delete=models.PROTECT,
        related_name='bookings'
    )
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='Pending'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['slot'],
                condition=Q(status='Pending'),
                name='unique_pending_booking_per_slot'
            )
        ]

    def __str__(self):
        return f"{self.user.username} - {self.slot}"

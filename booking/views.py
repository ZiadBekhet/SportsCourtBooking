
from datetime import datetime

from django.db import transaction, IntegrityError
from django.db.models import Q
from django.utils import timezone

from rest_framework import viewsets, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, IsAdminUser, AllowAny
from rest_framework.response import Response

from .models import Court, TimeSlot, Booking
from .serializers import (
    RegisterSerializer,
    CourtSerializer,
    TimeSlotSerializer,
    BookingSerializer
)


# Helper Function

def slot_has_started(slot):

    slot_datetime = datetime.combine(
        slot.slot_date,
        slot.start_time
    )

    slot_datetime = timezone.make_aware(
        slot_datetime,
        timezone.get_current_timezone()
    )

    return timezone.now() >= slot_datetime


# User Registration

@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):

    serializer = RegisterSerializer(data=request.data)

    if serializer.is_valid():

        serializer.save()

        return Response(
            {
                'message': 'Player registered successfully.',
                'user': serializer.data
            },
            status=status.HTTP_201_CREATED
        )

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )


# Function-Based Views

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def court_list(request):

    courts = Court.objects.filter(is_active=True)

    serializer = CourtSerializer(courts, many=True)

    return Response(
        serializer.data,
        status=status.HTTP_200_OK
    )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def available_slots(request):

    today = timezone.localdate()
    current_time = timezone.localtime().time()

    slots = TimeSlot.objects.filter(
        Q(slot_date__gt=today) |
        Q(slot_date=today, start_time__gt=current_time),
        is_available=True,
        court__is_active=True
    )

    serializer = TimeSlotSerializer(slots, many=True)

    return Response(
        serializer.data,
        status=status.HTTP_200_OK
    )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_booking(request):

    slot_id = request.data.get('slot')

    if not slot_id:
        return Response(
            {'error': 'Slot ID is required.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        with transaction.atomic():

            slot = TimeSlot.objects.select_for_update().get(
                id=slot_id
            )

            if not slot.court.is_active:
                return Response(
                    {'error': 'This court is not active.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if slot_has_started(slot):
                return Response(
                    {'error': 'This time slot has already started.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if not slot.is_available:
                return Response(
                    {'error': 'This slot is not available.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            existing_booking = Booking.objects.filter(
                slot=slot,
                status='Pending'
            ).exists()

            if existing_booking:
                return Response(
                    {'error': 'This slot is already booked.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            booking = Booking.objects.create(
                user=request.user,
                slot=slot,
                status='Pending'
            )

            slot.is_available = False
            slot.save(update_fields=['is_available'])

            serializer = BookingSerializer(booking)

            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED
            )

    except TimeSlot.DoesNotExist:
        return Response(
            {'error': 'Time slot not found.'},
            status=status.HTTP_404_NOT_FOUND
        )

    except IntegrityError:
        return Response(
            {'error': 'This slot has already been booked.'},
            status=status.HTTP_400_BAD_REQUEST
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_bookings(request):

    bookings = Booking.objects.filter(
        user=request.user
    ).select_related('slot', 'slot__court')

    serializer = BookingSerializer(
        bookings,
        many=True
    )

    return Response(
        serializer.data,
        status=status.HTTP_200_OK
    )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def cancel_booking(request, booking_id):

    try:
        with transaction.atomic():

            booking = Booking.objects.select_for_update().get(
                id=booking_id,
                user=request.user
            )

            if booking.status != 'Pending':
                return Response(
                    {'error': 'Only pending bookings can be cancelled.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            slot = TimeSlot.objects.select_for_update().get(
                id=booking.slot_id
            )

            if slot_has_started(slot):
                return Response(
                    {'error': 'This booking can no longer be cancelled.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            booking.status = 'Cancelled'
            booking.save(update_fields=['status'])

            slot.is_available = True
            slot.save(update_fields=['is_available'])

            return Response(
                {'message': 'Booking cancelled successfully.'},
                status=status.HTTP_200_OK
            )

    except Booking.DoesNotExist:
        return Response(
            {'error': 'Booking not found.'},
            status=status.HTTP_404_NOT_FOUND
        )


# ViewSets

class CourtViewSet(viewsets.ModelViewSet):

    serializer_class = CourtSerializer

    def get_queryset(self):

        if self.request.user.is_staff:
            return Court.objects.all()

        return Court.objects.filter(is_active=True)

    def get_permissions(self):

        if self.action in [
            'create',
            'update',
            'partial_update',
            'destroy'
        ]:
            return [IsAdminUser()]

        return [IsAuthenticated()]


class TimeSlotViewSet(viewsets.ModelViewSet):

    serializer_class = TimeSlotSerializer

    def get_queryset(self):

        if self.request.user.is_staff:
            return TimeSlot.objects.all()

        today = timezone.localdate()
        current_time = timezone.localtime().time()

        return TimeSlot.objects.filter(
            Q(slot_date__gt=today) |
            Q(slot_date=today, start_time__gt=current_time),
            is_available=True,
            court__is_active=True
        )

    def get_permissions(self):

        if self.action in [
            'create',
            'update',
            'partial_update',
            'destroy'
        ]:
            return [IsAdminUser()]

        return [IsAuthenticated()]


class BookingViewSet(viewsets.ReadOnlyModelViewSet):

    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        if self.request.user.is_staff:
            return Booking.objects.all()

        return Booking.objects.filter(
            user=self.request.user
        ).select_related('slot', 'slot__court')

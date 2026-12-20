
from rest_framework import serializers
from django.contrib.auth.models import User

from .models import Court, TimeSlot, Booking


class RegisterSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        min_length=8
    )

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password']

    def create(self, validated_data):

        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email', ''),
            password=validated_data['password']
        )

        return user


class CourtSerializer(serializers.ModelSerializer):

    class Meta:
        model = Court
        fields = '__all__'


class TimeSlotSerializer(serializers.ModelSerializer):

    class Meta:
        model = TimeSlot
        fields = '__all__'

    def validate(self, data):

        court = data.get(
            'court',
            self.instance.court if self.instance else None
        )

        start_time = data.get(
            'start_time',
            self.instance.start_time if self.instance else None
        )

        end_time = data.get(
            'end_time',
            self.instance.end_time if self.instance else None
        )

        if court and not court.is_active:
            raise serializers.ValidationError(
                'Cannot create a time slot for an inactive court.'
            )

        if start_time and end_time and end_time <= start_time:
            raise serializers.ValidationError(
                'End time must be after start time.'
            )

        return data


class BookingSerializer(serializers.ModelSerializer):

    class Meta:
        model = Booking
        fields = '__all__'
        read_only_fields = ['user', 'status', 'created_at']

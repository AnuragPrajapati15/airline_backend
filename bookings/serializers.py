from rest_framework import serializers
from bookings.models import Booking


class BookingCreateSerializer(serializers.ModelSerializer):
    """
    Used only for creating a booking (INITIATED state).
    """

    class Meta:
        model = Booking
        fields = ["id", "seat"]
        read_only_fields = ["id"]

    def validate_seat(self, seat):
        if seat.is_locked:
            raise serializers.ValidationError("Seat is already locked.")
        return seat


class BookingListSerializer(serializers.ModelSerializer):
    seat_number = serializers.CharField(source="seat.seat_number", read_only=True)
    flight_code = serializers.CharField(source="seat.flight.code", read_only=True)

    class Meta:
        model = Booking
        fields = [
            "id",
            "flight_code",
            "seat_number",
            "state",
            "created_at",
        ]


class BookingDetailSerializer(serializers.ModelSerializer):
    seat_number = serializers.CharField(source="seat.seat_number", read_only=True)
    flight_code = serializers.CharField(source="seat.flight.code", read_only=True)
    hold_expires_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = Booking
        fields = [
            "id",
            "flight_code",
            "seat_number",
            "state",
            "hold_expires_at",
            "created_at",
        ]



from django.db import transaction
from django.utils import timezone
from datetime import timedelta
from bookings.models import Booking, Seat, BookingState
from bookings.services.state_machine import validate_transition

class BookingService:

    @staticmethod
    @transaction.atomic
    def hold_seat(booking: Booking):
        seat = Seat.objects.select_for_update().get(id=booking.seat_id)

        if seat.is_locked:
            raise ValueError("Seat already locked")

        validate_transition(booking.state, BookingState.SEAT_HELD)

        seat.is_locked = True
        seat.save()

        booking.state = BookingState.SEAT_HELD
        booking.hold_expires_at = timezone.now() + timedelta(minutes=10)
        booking.save()

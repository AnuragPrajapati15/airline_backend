from celery import shared_task
from django.utils import timezone
from bookings.models import Booking, BookingState
from django.db import transaction


@shared_task(bind=True, autoretry_for=(Exception,), retry_kwargs={"max_retries": 3, "countdown": 5})
def expire_seat_holds(self):
    with transaction.atomic():
        expired = Booking.objects.select_for_update().select_related("seat").filter(
            state=BookingState.SEAT_HELD,
            hold_expires_at__lt=timezone.now()
        )

        for booking in expired:
            booking.state = BookingState.EXPIRED
            booking.seat.is_locked = False
            booking.seat.save(update_fields=["is_locked"])
            booking.save(update_fields=["state"])

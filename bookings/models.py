from django.conf import settings
from django.db import models
from django.utils import timezone
from datetime import timedelta


class BookingState(models.TextChoices):
    INITIATED = "INITIATED"
    SEAT_HELD = "SEAT_HELD"
    PAYMENT_PENDING = "PAYMENT_PENDING"
    CONFIRMED = "CONFIRMED"
    CANCELLED = "CANCELLED"
    EXPIRED = "EXPIRED"
    REFUNDED = "REFUNDED"

class Flight(models.Model):
    code = models.CharField(max_length=20, unique=True)
    origin = models.CharField(max_length=100)
    destination = models.CharField(max_length=100)
    departure_time = models.DateTimeField()

    def __str__(self):
        return self.code
    

class Seat(models.Model):
    flight = models.ForeignKey(Flight, on_delete=models.CASCADE, related_name="seats")
    seat_number = models.CharField(max_length=5)
    is_locked = models.BooleanField(default=False)

    class Meta:
        unique_together = ("flight", "seat_number")

    def __str__(self):
        return f"{self.flight.code} - {self.seat_number}"
    

class Booking(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    seat = models.ForeignKey(Seat, on_delete=models.PROTECT)
    state = models.CharField(
        max_length=20,
        choices=BookingState.choices,
        default=BookingState.INITIATED
    )
    hold_expires_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_hold_expired(self):
        return self.hold_expires_at and timezone.now() > self.hold_expires_at
    

class Payment(models.Model):
    booking = models.OneToOneField("Booking", on_delete=models.CASCADE)
    success = models.BooleanField()
    created_at = models.DateTimeField(auto_now_add=True)


class Refund(models.Model):
    booking = models.OneToOneField("Booking", on_delete=models.CASCADE)
    processed_at = models.DateTimeField(auto_now_add=True)
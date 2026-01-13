from bookings.models import BookingState

ALLOWED_TRANSITIONS = {
    BookingState.INITIATED: [BookingState.SEAT_HELD],
    BookingState.SEAT_HELD: [
        BookingState.PAYMENT_PENDING,
        BookingState.EXPIRED
    ],
    BookingState.PAYMENT_PENDING: [BookingState.CONFIRMED],
    BookingState.CONFIRMED: [BookingState.CANCELLED],
    BookingState.CANCELLED: [BookingState.REFUNDED],
}

def validate_transition(current, target):
    if target not in ALLOWED_TRANSITIONS.get(current, []):
        raise ValueError(f"Invalid transition {current} → {target}")

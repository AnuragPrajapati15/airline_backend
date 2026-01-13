from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework.generics import CreateAPIView, ListAPIView, RetrieveAPIView
from rest_framework.exceptions import ValidationError, NotFound

from bookings.models import Booking, BookingState, Payment, Refund
from bookings.services.state_machine import validate_transition
from bookings.services.booking_service import BookingService
from bookings.serializers import (
    BookingCreateSerializer,
    BookingListSerializer,
    BookingDetailSerializer,
)




class BookingCreateView(CreateAPIView):
    serializer_class = BookingCreateSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class BookingListView(ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = BookingListSerializer
    def get_queryset(self):
        return Booking.objects.filter(user=self.request.user)
    

class BookingDetailView(RetrieveAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = BookingDetailSerializer
    def get_queryset(self):
        return Booking.objects.filter(user=self.request.user)


class HoldSeatView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            booking = Booking.objects.select_related("seat").get(
                id=pk, user=request.user
            )

            BookingService.hold_seat(booking)

            return Response(
                {"status": BookingState.SEAT_HELD},
                status=status.HTTP_200_OK,
            )

        except Booking.DoesNotExist:
            return Response({"error": "Booking not found"}, status=404)

        except ValueError as e:
            return Response({"error": str(e)}, status=400)

        except Exception:
            return Response(
                {"error": "Internal server error"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

    

class PayBookingView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            booking = Booking.objects.select_related("seat").get(
                id=pk, user=request.user
            )

            if booking.is_hold_expired():
                validate_transition(booking.state, BookingState.EXPIRED)

                booking.state = BookingState.EXPIRED
                booking.seat.is_locked = False
                booking.seat.save(update_fields=["is_locked"])
                booking.save(update_fields=["state"])

                return Response(
                    {"error": "Seat hold expired"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            validate_transition(booking.state, BookingState.PAYMENT_PENDING)
            booking.state = BookingState.PAYMENT_PENDING
            booking.save(update_fields=["state"])

            payment_success = request.data.get("success", True)

            Payment.objects.create(
                booking=booking,
                success=payment_success,
            )

            if not payment_success:
                booking.state = BookingState.CANCELLED
                booking.seat.is_locked = False
                booking.seat.save(update_fields=["is_locked"])
                booking.save(update_fields=["state"])

                return Response(
                    {"error": "Payment failed"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            validate_transition(
                BookingState.PAYMENT_PENDING,
                BookingState.CONFIRMED,
            )
            booking.state = BookingState.CONFIRMED
            booking.save(update_fields=["state"])

            return Response({"status": BookingState.CONFIRMED})

        except Booking.DoesNotExist:
            return Response({"error": "Booking not found"}, status=404)

        except ValueError as e:
            return Response({"error": str(e)}, status=400)

        except Exception:
            return Response(
                {"error": "Internal server error"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class CancelBookingView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            booking = Booking.objects.select_related("seat").get(
                id=pk, user=request.user
            )

            validate_transition(booking.state, BookingState.CANCELLED)

            booking.state = BookingState.CANCELLED
            booking.seat.is_locked = False
            booking.seat.save(update_fields=["is_locked"])
            booking.save(update_fields=["state"])

            return Response({"status": BookingState.CANCELLED})

        except Booking.DoesNotExist:
            return Response({"error": "Booking not found"}, status=404)

        except ValueError as e:
            return Response({"error": str(e)}, status=400)

        except Exception:
            return Response(
                {"error": "Internal server error"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )



class RefundBookingView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            booking = Booking.objects.get(id=pk, user=request.user)

            validate_transition(booking.state, BookingState.REFUNDED)

            if hasattr(booking, "refund"):
                return Response(
                    {"error": "Refund already processed"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            Refund.objects.create(booking=booking)
            booking.state = BookingState.REFUNDED
            booking.save(update_fields=["state"])

            return Response({"status": BookingState.REFUNDED})

        except Booking.DoesNotExist:
            return Response({"error": "Booking not found"}, status=404)

        except ValueError as e:
            return Response({"error": str(e)}, status=400)

        except Exception:
            return Response(
                {"error": "Internal server error"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


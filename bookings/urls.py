from django.urls import path
from bookings.views import ( BookingCreateView, BookingListView, BookingDetailView,
                                HoldSeatView, PayBookingView, CancelBookingView,
                                RefundBookingView)

urlpatterns = [
    path("bookings/", BookingCreateView.as_view()),
    path("bookings/list/", BookingListView.as_view()),
    path("bookings/<int:pk>/", BookingDetailView.as_view()),

    path("bookings/<int:pk>/hold-seat/", HoldSeatView.as_view()),
    path("bookings/<int:pk>/pay/", PayBookingView.as_view()),
    path("bookings/<int:pk>/cancel/", CancelBookingView.as_view()),
    path("bookings/<int:pk>/refund/", RefundBookingView.as_view()),

]
from django.contrib import admin
from bookings.models import Flight, Seat, Booking, Payment, Refund

admin.site.register(Flight)
admin.site.register(Seat)
admin.site.register(Booking)
admin.site.register(Payment)
admin.site.register(Refund)

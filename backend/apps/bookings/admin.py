from django.contrib import admin

from .models import Booking, CheckIn


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("contact_name", "route", "party_size", "travel_date", "status")
    list_filter = ("status", "travel_date")
    search_fields = ("contact_name", "phone", "route__title")


@admin.register(CheckIn)
class CheckInAdmin(admin.ModelAdmin):
    list_display = ("booking", "status", "actual_arrivals", "no_show_reason", "checked_at")
    list_filter = ("status", "no_show_reason", "checked_at")
    search_fields = ("booking__contact_name", "booking__phone")

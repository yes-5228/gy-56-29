from rest_framework import serializers

from .models import Booking, CheckIn


class BookingSerializer(serializers.ModelSerializer):
    route_title = serializers.CharField(source="route.title", read_only=True)
    route_city = serializers.CharField(source="route.city", read_only=True)
    status_label = serializers.CharField(source="get_status_display", read_only=True)
    group_enrolled = serializers.IntegerField(source="route.enrolled_count", read_only=True)
    min_group_size = serializers.IntegerField(source="route.min_group_size", read_only=True)
    group_progress = serializers.IntegerField(source="route.group_progress", read_only=True)
    check_in_status = serializers.CharField(source="check_in.status", read_only=True, default=None)
    check_in_status_label = serializers.SerializerMethodField()

    class Meta:
        model = Booking
        fields = [
            "id",
            "route",
            "route_title",
            "route_city",
            "contact_name",
            "phone",
            "party_size",
            "travel_date",
            "status",
            "status_label",
            "remark",
            "group_enrolled",
            "min_group_size",
            "group_progress",
            "created_at",
            "check_in_status",
            "check_in_status_label",
        ]

    def get_check_in_status_label(self, obj):
        if hasattr(obj, "check_in") and obj.check_in:
            return obj.check_in.get_status_display()
        return None


class CheckInSerializer(serializers.ModelSerializer):
    status_label = serializers.CharField(source="get_status_display", read_only=True)
    no_show_reason_label = serializers.CharField(source="get_no_show_reason_display", read_only=True)
    contact_name = serializers.CharField(source="booking.contact_name", read_only=True)
    phone = serializers.CharField(source="booking.phone", read_only=True)
    party_size = serializers.IntegerField(source="booking.party_size", read_only=True)
    route_title = serializers.CharField(source="booking.route.title", read_only=True)
    travel_date = serializers.DateField(source="booking.travel_date", read_only=True)

    class Meta:
        model = CheckIn
        fields = [
            "id",
            "booking",
            "contact_name",
            "phone",
            "party_size",
            "route_title",
            "travel_date",
            "status",
            "status_label",
            "actual_arrivals",
            "no_show_reason",
            "no_show_reason_label",
            "no_show_detail",
            "checked_at",
            "remark",
        ]

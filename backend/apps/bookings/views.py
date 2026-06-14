from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Booking, CheckIn
from .serializers import BookingSerializer, CheckInSerializer


class BookingViewSet(viewsets.ModelViewSet):
    serializer_class = BookingSerializer

    def get_queryset(self):
        queryset = Booking.objects.select_related("route", "check_in").all()
        route_id = self.request.query_params.get("route")
        status = self.request.query_params.get("status")
        if route_id:
            queryset = queryset.filter(route_id=route_id)
        if status:
            queryset = queryset.filter(status=status)
        return queryset


class CheckInViewSet(viewsets.ModelViewSet):
    serializer_class = CheckInSerializer

    def get_queryset(self):
        queryset = CheckIn.objects.select_related("booking", "booking__route").all()
        booking_id = self.request.query_params.get("booking")
        route_id = self.request.query_params.get("route")
        status = self.request.query_params.get("status")
        if booking_id:
            queryset = queryset.filter(booking_id=booking_id)
        if route_id:
            queryset = queryset.filter(booking__route_id=route_id)
        if status:
            queryset = queryset.filter(status=status)
        return queryset

    def create(self, request, *args, **kwargs):
        booking_id = request.data.get("booking")
        status_val = request.data.get("status")
        if status_val == "arrived":
            request.data.setdefault("actual_arrivals", Booking.objects.get(id=booking_id).party_size)
        return super().create(request, *args, **kwargs)

    def update(self, request, *args, **kwargs):
        status_val = request.data.get("status")
        if status_val == "arrived" and not request.data.get("actual_arrivals"):
            instance = self.get_object()
            request.data.setdefault("actual_arrivals", instance.booking.party_size)
        return super().update(request, *args, **kwargs)

    @action(detail=False, methods=["post"], url_path="batch-create")
    def batch_create(self, request):
        items = request.data.get("items", [])
        results = []
        errors = []
        for idx, item in enumerate(items):
            serializer = self.get_serializer(data=item)
            if serializer.is_valid():
                booking_id = item.get("booking")
                status_val = item.get("status")
                if status_val == "arrived":
                    try:
                        booking = Booking.objects.get(id=booking_id)
                        serializer.validated_data.setdefault("actual_arrivals", booking.party_size)
                    except Booking.DoesNotExist:
                        pass
                CheckIn.objects.filter(booking_id=booking_id).delete()
                serializer.save()
                results.append(serializer.data)
            else:
                errors.append({"index": idx, "errors": serializer.errors})
        return Response({"results": results, "errors": errors}, status=status.HTTP_200_OK)

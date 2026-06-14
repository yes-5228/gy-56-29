from rest_framework.routers import DefaultRouter

from .views import BookingViewSet, CheckInViewSet

router = DefaultRouter()
router.register("", BookingViewSet, basename="booking")
router.register("check-ins", CheckInViewSet, basename="check-in")

urlpatterns = router.urls

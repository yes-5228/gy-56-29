from django.db import models

from apps.routes.models import TravelRoute


class Booking(models.Model):
    STATUS_CHOICES = [
        ("pending", "待确认"),
        ("confirmed", "已确认"),
        ("cancelled", "已取消"),
    ]

    route = models.ForeignKey(TravelRoute, related_name="bookings", on_delete=models.CASCADE)
    contact_name = models.CharField("联系人", max_length=60)
    phone = models.CharField("手机号", max_length=30)
    party_size = models.PositiveIntegerField("报名人数", default=1)
    travel_date = models.DateField("出行日期")
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="pending")
    remark = models.CharField("备注", max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "id"]

    def __str__(self):
        return f"{self.contact_name} - {self.route.title}"


class CheckIn(models.Model):
    STATUS_CHOICES = [
        ("arrived", "已到达"),
        ("not_arrived", "未到达"),
    ]

    NO_SHOW_REASON_CHOICES = [
        ("illness", "身体不适"),
        ("traffic", "交通延误"),
        ("personal", "个人原因"),
        ("other", "其他原因"),
    ]

    booking = models.OneToOneField(Booking, related_name="check_in", on_delete=models.CASCADE)
    status = models.CharField("签到状态", max_length=20, choices=STATUS_CHOICES)
    actual_arrivals = models.PositiveIntegerField("实际到达人数", default=0)
    no_show_reason = models.CharField(
        "未到原因", max_length=20, choices=NO_SHOW_REASON_CHOICES, blank=True
    )
    no_show_detail = models.CharField("未到原因详情", max_length=200, blank=True)
    checked_at = models.DateTimeField("签到时间", auto_now_add=True)
    remark = models.CharField("备注", max_length=200, blank=True)

    class Meta:
        ordering = ["-checked_at", "id"]

    def __str__(self):
        return f"{self.booking.contact_name} - {self.get_status_display()}"

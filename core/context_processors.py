from .models import Notification


def notification_count(request):

    if request.user.is_authenticated:

        return {

            "notification_count":
            Notification.objects.filter(
                user=request.user,
                is_read=False
            ).count(),

            "latest_notifications":
            Notification.objects.filter(
                user=request.user,
                is_read=False
            ).order_by("-created_at")[:5]

        }

    return {
        "notification_count": 0,
        "latest_notifications": []
    }
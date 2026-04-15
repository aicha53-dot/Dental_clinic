from legacy_app.models import Notification


def notifications_context(request):
    if not request.session.get("legacy_user_id"):
        return {
            "topbar_notifications": [],
            "topbar_notifications_count": 0,
        }

    role = (request.session.get("legacy_role") or "").lower()
    user_id = request.session.get("legacy_user_id")

    queryset = Notification.objects.select_related("utilisateur").order_by("-date_notification", "-id")
    if role != "admin" and user_id:
        queryset = queryset.filter(utilisateur_id=user_id)

    notifications = list(queryset[:6])
    return {
        "topbar_notifications": notifications,
        "topbar_notifications_count": len(notifications),
    }

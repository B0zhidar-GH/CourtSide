from .models import NotificationTask


async def send_notification(recipient_id, message):
    task = await NotificationTask.objects.acreate(
        recipient_id=recipient_id,
        message=message
    )
    return task
import asyncio

from django.core.mail import message
from django.core.management.base import BaseCommand
from django.utils import timezone

from notifications.models import Notification, NotificationTask

async def process_notification_tasks():

    while True:
        task = await (NotificationTask.objects.filter(status=NotificationTask.Status.PENDING).
                      order_by('created_at').afirst())

        if task is None:

            await asyncio.sleep(2)
            continue

        task.status = NotificationTask.Status.PROCESSING
        await task.asave()

        try:

            await Notification.objects.acreate(recipient_id=task.recipient_id, message=task.message)

            task.status = NotificationTask.Status.COMPLETED
            task.processed_at = timezone.now()

            await task.asave()

            print(f'Task {task.pk} completed successfully!')

        except Exception as error:

            task.status = NotificationTask.Status.FAILED
            task.error_message = str(error)
            task.processed_at = timezone.now()

            await task.asave()

            print(f'Task {task.pk} failed: {error}!')

class Command(BaseCommand):

    help = 'Runs the asynchronous notification worker.'

    def handle(self, *args, **options):

        try:

            asyncio.run(process_notification_tasks())

        except KeyboardInterrupt:

            self.stdout.write(self.style.WARNING('Notification worker stopped.'))
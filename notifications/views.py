from django.shortcuts import render
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView
from django.views import View
from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator

from .models import Notification

# Create your views here.

class NotificationListView(LoginRequiredMixin, ListView):

    model = Notification
    template_name = 'notifications/notification_list.html'
    context_object_name = 'notifications'
    ordering = ['-created_at']

    def get_queryset(self):

        return Notification.objects.filter(recipient=self.request.user).order_by('-created_at')


@method_decorator(login_required, name='dispatch')
class MarkNotificationReadView(View):

    def post(self, request, pk):
        notification = get_object_or_404(Notification, pk=pk, recipient=request.user)

        notification.is_read = True
        notification.save(update_fields=['is_read'])

        return redirect('notification-list')
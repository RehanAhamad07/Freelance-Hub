from django.conf import settings as django_settings
from marketplace.models import Notification, SavedService, SavedJob

def user_extras(request):
    data = {
        'preferred_currency': request.session.get('preferred_currency', 'USD'),
        'currency_symbol': '$' if request.session.get('preferred_currency', 'USD') == 'USD' else '₹',
        'currency_rate': 1.0 if request.session.get('preferred_currency', 'USD') == 'USD' else 80.0,
        'user_unread_notifications_count': 0,
        'user_recent_notifications': [],
        'saved_services_ids': [],
        'saved_jobs_ids': [],
        'GOOGLE_OAUTH_CLIENT_ID': getattr(django_settings, 'GOOGLE_OAUTH_CLIENT_ID', ''),
    }

    if request.user.is_authenticated:
        notifs = Notification.objects.filter(recipient=request.user)
        data['user_unread_notifications_count'] = notifs.filter(is_read=False).count()
        data['user_recent_notifications'] = notifs[:10]
        data['saved_services_ids'] = list(SavedService.objects.filter(user=request.user).values_list('service_id', flat=True))
        data['saved_jobs_ids'] = list(SavedJob.objects.filter(user=request.user).values_list('job_id', flat=True))

    return data

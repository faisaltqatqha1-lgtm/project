from .models import AdminLog


def log_admin_action(request, action, target_model='', target_id='', details=None):
    AdminLog.objects.create(
        admin=request.user if request.user.is_authenticated else None,
        action=action,
        target_model=target_model,
        target_id=str(target_id) if target_id else '',
        details=details or {},
        ip_address=request.META.get('REMOTE_ADDR'),
    )

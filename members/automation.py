from datetime import timedelta
from django.utils import timezone
from .models import Member

def update_engagement_statuses():
    """
    Calculates attendance gaps and automatically updates member statuses.
    This should be run periodically (e.g., when the dashboard loads).
    """
    today = timezone.now().date()
    updated_count = 0

    # We only check active members to save processing time
    for member in Member.objects.filter(is_active=True):
        # Find the most recent time this member was present at ANY meeting
        last_present = member.attendance_records.filter(
            is_present=True
        ).order_by('-date').first()

        if not last_present:
            # If they have NEVER attended anything, use their joined date
            # If they just joined and haven't attended yet, we don't want to mark them dormant immediately
            base_date = member.joined_date or member.created_at.date()
        else:
            base_date = last_present.date

        days_inactive = (today - base_date).days

        new_status = 'active'
        if days_inactive >= 365:
            new_status = 'dormant'
        elif days_inactive >= 180: # 6 months
            new_status = 'sleeping'
        elif days_inactive >= 60: # 2 months
            new_status = 'warning'

        # Only update if the status has changed
        if member.engagement_status != new_status:
            member.engagement_status = new_status
            member.save()
            updated_count += 1

    return updated_count
    
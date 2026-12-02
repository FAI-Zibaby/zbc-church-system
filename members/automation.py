from django.conf import settings
from datetime import datetime
from django.utils import timezone
from .models import Member, MeetingType

def update_engagement_statuses():
    today = timezone.now().date()
    updated_count = 0
    launch_date_str = getattr(settings, 'ATTENDANCE_TRACKING_START_DATE', None)
    if launch_date_str:
        launch_date = datetime.strptime(launch_date_str, '%Y-%m-%d').date()
    else:
        launch_date = today
    # Get all 5 fixed meetings
    all_meetings = MeetingType.objects.all()
    if all_meetings.count() != 5:
        return 0 

    for member in Member.objects.filter(is_active=True):
        meetings_missed_for_1_month = 0
        meetings_missed_for_5_months = 0
        meetings_missed_for_12_months = 0

        for meeting in all_meetings:
            last_present = member.attendance_records.filter(
                meeting_type=meeting, is_present=True
            ).order_by('-date').first()

            if not last_present:
                # If they have NEVER attended this meeting, base it on the launch date
                # or their joined date (whichever is LATER).
                member_join_date = member.joined_date or member.created_at.date()
                base_date = max(member_join_date, launch_date)
            else:
                base_date = last_present.date

            days_inactive = (today - base_date).days

            # Do not count absences that happened before the system launched!
            if base_date < launch_date and not last_present:
                days_inactive = 0

            if days_inactive >= 365:
                meetings_missed_for_12_months += 1
            elif days_inactive >= 150:
                meetings_missed_for_5_months += 1
            elif days_inactive >= 30:
                meetings_missed_for_1_month += 1

        # --- THE COMPOSITE BADGE ASSIGNMENT ---
        new_status = 'active'

        # We use >= 3 (Majority) to trigger the badges
        if meetings_missed_for_12_months >= 3:
            new_status = 'dormant'
        elif meetings_missed_for_5_months >= 3:
            new_status = 'sleeping'
        elif meetings_missed_for_1_month >= 3:
            new_status = 'warning'

        if member.engagement_status != new_status:
            member.engagement_status = new_status
            member.save()
            updated_count += 1

import pytz
from zoneinfo import ZoneInfo
from datetime import timezone

import inc

def formatLocalDateTime(dt, time_zone=inc.TIMEZONE):
    if dt is None:
        return None
    
    # Đảm bảo datetime có timezone
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    
    # Chuyển sang timezone tương ứng và format
    tz = pytz.timezone(time_zone)
    dt = dt.astimezone(tz)
    return dt.strftime('%d-%m-%Y %H:%M:%S')

def formatCurrency(amount):
    return f"{amount:,.0f} VND"
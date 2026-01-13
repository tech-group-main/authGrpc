from datetime import datetime
from zoneinfo import ZoneInfo
from typing import Optional

def datetime_now(tz:Optional[ZoneInfo] = ZoneInfo("UTC")) -> datetime:
    return datetime.now(tz)
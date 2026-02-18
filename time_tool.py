from datetime import datetime
from pickup_time_checker import ScheduleTimeNormalizer


normalizer = ScheduleTimeNormalizer("America/Toronto")


def normalize_schedule_time(user_text: str) -> dict:
    """
    Normalize a user-provided time expression into ISO 8601 format.

    Handles natural language like:
      - "tomorrow evening 5 o'clock"
      - "today morning 10:30"
      - "next Friday 7 PM"

    Returns:
        dict with normalized_datetime, status (past/future), and suggestion.
    """
    current_time = datetime.now().isoformat()
    return normalizer.normalize(user_text=user_text, current_datetime=current_time)

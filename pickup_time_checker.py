import dateparser
import re
from datetime import datetime, timedelta
import pytz


class ScheduleTimeNormalizer:
    def __init__(self, timezone: str):
        """
        Initialize with a timezone (e.g., 'America/Toronto')
        """
        self.timezone = pytz.timezone(timezone)

    def _clean_time_text(self, text: str) -> str:
        """Clean and normalize user time expressions for better parsing."""
        text = text.lower().strip()

        # Convert dot time format (6.30 -> 6:30)
        text = re.sub(r'(\d+)\.(\d+)', r'\1:\2', text)

        # Remove "o'clock" / "o clock" / "oclock" variants
        text = re.sub(r"o[' ]?clock", "", text)

        # Remove "this" and "next" before day names (dateparser handles them natively)
        text = re.sub(r'\b(this|next)\s+(monday|tuesday|wednesday|thursday|friday|saturday|sunday)',
                      r'\2', text)

        # Remove filler words that confuse the parser
        text = re.sub(r'\bat\b', '', text)

        # Handle "evening 5" -> "5 pm", "morning 10" -> "10 am"
        morning_match = re.search(r'morning\s+(\d{1,2}(:\d{2})?)', text)
        if morning_match:
            time_part = morning_match.group(1)
            text = re.sub(r'morning\s+\d{1,2}(:\d{2})?', f'{time_part} am', text)
        elif 'morning' in text:
            text = text.replace('morning', 'am')

        evening_match = re.search(r'evening\s+(\d{1,2}(:\d{2})?)', text)
        if evening_match:
            time_part = evening_match.group(1)
            text = re.sub(r'evening\s+\d{1,2}(:\d{2})?', f'{time_part} pm', text)
        elif 'evening' in text:
            text = text.replace('evening', 'pm')

        night_match = re.search(r'night\s+(\d{1,2}(:\d{2})?)', text)
        if night_match:
            time_part = night_match.group(1)
            text = re.sub(r'night\s+\d{1,2}(:\d{2})?', f'{time_part} pm', text)
        elif 'night' in text:
            text = text.replace('night', 'pm')

        # Handle "5 evening" -> "5 pm"
        text = re.sub(r'(\d{1,2}(:\d{2})?)\s*evening', r'\1 pm', text)
        text = re.sub(r'(\d{1,2}(:\d{2})?)\s*morning', r'\1 am', text)
        text = re.sub(r'(\d{1,2}(:\d{2})?)\s*night', r'\1 pm', text)

        # Clean up extra spaces
        text = re.sub(r'\s+', ' ', text).strip()

        return text

    def normalize(self, user_text: str, current_datetime: str) -> dict:
        """
        Convert natural language time into ISO 8601 datetime.

        Args:
            user_text (str): Natural language time (e.g., "tomorrow evening 5")
            current_datetime (str): Current system time in ISO 8601 format

        Returns:
            dict with normalized_datetime, status, and suggested_next_valid_time
        """

        try:
            now = datetime.fromisoformat(current_datetime)

            if now.tzinfo is None:
                now = self.timezone.localize(now)
            else:
                now = now.astimezone(self.timezone)

            cleaned_text = self._clean_time_text(user_text)

            parsed = dateparser.parse(
                cleaned_text,
                settings={
                    "RELATIVE_BASE": now,
                    "TIMEZONE": str(self.timezone),
                    "RETURN_AS_TIMEZONE_AWARE": True,
                    "PREFER_DATES_FROM": "future",
                    "DATE_ORDER": "DMY"
                }
            )

            if not parsed:
                return {
                    "error": f"Could not understand the time: '{user_text}'. "
                             "Please try something like 'tomorrow 5 PM' or '2025-03-15 18:00'."
                }

            parsed = parsed.astimezone(self.timezone)

            is_past = parsed < now

            return {
                "original_text": user_text,
                "normalized_datetime": parsed.isoformat(),
                "human_readable": parsed.strftime("%A, %B %d, %Y at %I:%M %p"),
                "status": "past" if is_past else "future",
                "suggested_next_valid_time": (
                    (parsed + timedelta(days=1)).isoformat()
                    if is_past else None
                )
            }

        except Exception as e:
            return {"error": str(e)}

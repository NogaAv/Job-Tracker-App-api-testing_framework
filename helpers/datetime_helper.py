from datetime import datetime
from email.utils import parsedate_to_datetime

# NOTE:
# Responses from server - returned with timestamps in ISO format, but with no UTC marker -> Naive (local/unspecified) time.
# DB - stores timestamps as custom datetime format '%Y-%m-%d %H:%M:%S'

# Validate a server timestamp by checking both its ISO 8601 format and that it falls within a small tolerance window around your local UTC time.
# compare the JSON payload timestamp against the server's own HTTP Date response header.
def iso_datetime_body_vs_header_comparator(response, timestamp_field_name):
    """Verify that a JSON timestamp is within two seconds of the HTTP Date header.
    Args:
        response: HTTP response containing a JSON timestamp and a ``Date`` header.
        timestamp_field_name: Key of the timestamp in the JSON response body.
    Raises:
        AssertionError: If the parsed timestamps differ by more than two seconds.
    """
    # Parse JSON body timestamp
    server_iso_datetime = response.json()[timestamp_field_name]
    body_dt = datetime.fromisoformat(server_iso_datetime)
    # Parse standard HTTP Date header (e.g., 'Sun, 13 Dec 2026 07:13:07 GMT')
    header_dt = parsedate_to_datetime(response.headers["Date"])
    # For getting delta time between two dates and performing subtraction operation, dropping 'tzinfo=timezone.utc' from the datetime utc aware object if exists, and make it naive datetime:
    header_dt = header_dt.replace(tzinfo=None)
    body_dt = body_dt.replace(tzinfo=None)
    # HTTP Date headers only have 1-second precision, so allow a 2-second delta
    delta_seconds = abs((body_dt - header_dt).total_seconds())
    assert delta_seconds <= 2, (
        f"Timestamp mismatch: JSON '{timestamp_field_name}'={server_iso_datetime}, "
        f"HTTP Date={response.headers['Date']}, delta={delta_seconds:.3f}s"
    )

def convert_iso_to_datetime(iso_date: str) -> str:
    if not isinstance(iso_date, str) or 'T' not in iso_date:
        return iso_date
    # Parse the ISO string and format with a space separator
    dt = datetime.fromisoformat(iso_date)
    formatted_date = dt.strftime('%Y-%m-%d %H:%M:%S')
    return formatted_date


def convert_datetime_to_iso(dt):
    if not isinstance(dt, str):
        return dt
    dt_obj = datetime.fromisoformat(dt)
    return dt_obj.isoformat()

def has_datetime_format(value: str, fmt: str='%Y-%m-%d %H:%M:%S') -> bool:
    try:
        datetime.strptime(value, fmt)
        return True
    except (ValueError, TypeError):
        return False

def is_iso_datetime(value: str) -> bool:
    try:
        datetime.fromisoformat(value)
        return True
    except (ValueError, TypeError):
        return False

def clean_ms_from_datetime_format(dt, fmt='%Y-%m-%d %H:%M:%S.%f'):
    if has_datetime_format(dt, fmt):
        return dt.split(".")[0]
    return dt

def clean_ms_from_iso_format(iso_date):
    if is_iso_datetime(iso_date):
        return iso_date.split(".")[0]
    return iso_date
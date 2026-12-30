from datetime import datetime, timezone

from configs.settings import endpoints
from helpers.datetime_helper import convert_datetime_to_iso, clean_ms_from_iso_format

expected_api_keys_response_fields = {"id", "name", "key_prefix", "is_active","last_used_at",
                                     "expires_at", "created_at", "updated_at", "api_key"}

delete_endpoint = endpoints["api_keys"]["delete"]["api_keys"]
post_endpoint = endpoints["api_keys"]["post"]["api_keys"]
get_endpoint = endpoints["api_keys"]["get"]["api_keys"]

api_keys_all_db_keys = "id, user_id, name, key_prefix, hashed_key, is_active, last_used_at, expires_at, created_at, updated_at"

# gets any available valid api keys the client already has
def get_valid_api_keys(api_client):
    user_api_keys_list = api_client.get_json(get_endpoint)
    for keys in user_api_keys_list:
        if not is_api_keys_expired(keys["expires_at"]):
            return keys
    return None

def create_api_keys(api_client, api_keys_name="Postman testing key", expires_at=None):
    create_api_key_payload = {
        "name": f"{api_keys_name}",
        "expires_at": expires_at
    }
    created_keys = api_client.post_json(post_endpoint, create_api_key_payload)
    return created_keys

    # arg 'expires_at_utc_str' - Timestamp from server response
def is_api_keys_expired(expires_at_utc_str):
    if expires_at_utc_str is None:
            return False
    # Parse into a timezone-aware datetime object (Python 3.11+ handles 'Z' directly)
    expires_at = datetime.fromisoformat(expires_at_utc_str)
    # Get the current time in UTC
    now_utc = datetime.now(timezone.utc)
    # Check if the key is still usable
    if now_utc < expires_at:
        print("Key is still valid and usable.")
        return False
    else:
        print("Key is expired.")
        return True


def delete_api_keys(api_client, api_key_id):
    api_client.delete(f"{delete_endpoint}/{api_key_id}")

def convert_db_api_keys_result_to_response_format(db_api_keys):
    if "is_active" in db_api_keys and db_api_keys["is_active"]:
        db_api_keys["is_active"] = "True" if db_api_keys["is_active"] == 1 else "False"
    if "expires_at" in db_api_keys and db_api_keys["expires_at"]:
        iso_expires_at = convert_datetime_to_iso(db_api_keys["expires_at"])
        db_api_keys["expires_at"] = clean_ms_from_iso_format(iso_expires_at)
    if "last_used_at" in db_api_keys and db_api_keys["last_used_at"]:
        iso_last_used_at = convert_datetime_to_iso(db_api_keys["last_used_at"])
        db_api_keys["last_used_at"] = clean_ms_from_iso_format(iso_last_used_at)
    if "created_at" in db_api_keys and db_api_keys["created_at"]:
        iso_created_at = convert_datetime_to_iso(db_api_keys["created_at"])
        db_api_keys["created_at"] = clean_ms_from_iso_format(iso_created_at)
    if "updated_at" in db_api_keys and db_api_keys["updated_at"]:
        iso_updated_at = convert_datetime_to_iso(db_api_keys["updated_at"])
        db_api_keys["updated_at"] = clean_ms_from_iso_format(iso_updated_at)
    return db_api_keys
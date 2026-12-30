from datetime import datetime, timedelta

import pytest

from helpers.api_keys_helper import expected_api_keys_response_fields, delete_api_keys
from helpers.datetime_helper import is_iso_datetime, iso_datetime_body_vs_header_comparator
from helpers.error_helper import verify_error_response
from tests.constants import API_KEYS_POST_ENDPOINT


def test_verify_auth_user_can_create_api_keys_with_name_only(api_client, sql_client):
    api_keys_name = "Postman testing key"
    create_api_key_payload = {
        "name": f"{api_keys_name}"
    }

    created_keys = api_client.post(API_KEYS_POST_ENDPOINT, create_api_key_payload)
    created_keys_json = created_keys.json()

    assert created_keys_json
    assert created_keys_json.keys() == expected_api_keys_response_fields
    assert isinstance(created_keys_json["id"], int)
    assert created_keys_json["name"] == api_keys_name
    assert created_keys_json["key_prefix"] == created_keys_json["api_key"][:20]
    assert created_keys_json["key_prefix"].startswith("jt_live_")
    assert isinstance(created_keys_json["is_active"], bool)
    assert created_keys_json["last_used_at"] is None
    assert created_keys_json["expires_at"] is None

    assert is_iso_datetime(created_keys_json["created_at"])
    assert is_iso_datetime(created_keys_json["updated_at"])
    assert created_keys_json["created_at"] == created_keys_json["updated_at"]
    assert created_keys_json["api_key"].startswith(created_keys_json["key_prefix"])
    assert created_keys_json["is_active"] == True
    iso_datetime_body_vs_header_comparator(created_keys, "created_at")


    full_api_key = created_keys_json["api_key"]
    api_key_id = created_keys_json["id"]
    api_key_prefix = created_keys_json["key_prefix"]

    # go to api-keys database and verify the key is not stored as plain text
    sql = f"""
                SELECT hashed_key, key_prefix
                FROM api_keys
                WHERE id = {api_key_id}
                ORDER BY id DESC;
            """

    db_api_keys = sql_client.execute_query(sql)
    assert db_api_keys[0]['key_prefix'] == api_key_prefix
    assert db_api_keys[0]['hashed_key'] != full_api_key

    delete_api_keys(api_client, api_key_id)

#test sending expires_at as custom datetime
def test_verify_user_can_create_keys_with_expiration_time(api_client):
    api_keys_name = "Postman testing key"
    expired_future_dt = (datetime.now() + timedelta(hours=3))
    # send expired_at in request as custom datetime format
    datetime_expired_at = expired_future_dt.strftime("%Y-%m-%d %H:%M:%S")
    # expected to get expired_at in response in ISO format. dropping the microseconds
    iso_expired_at = expired_future_dt.isoformat(timespec="seconds")

    create_api_key_payload = {
        "name": f"{api_keys_name}",
        "expires_at": f"{datetime_expired_at}"
    }

    created_keys_json = api_client.post_json(API_KEYS_POST_ENDPOINT, create_api_key_payload)
    api_key_id = created_keys_json["id"]

    assert created_keys_json["expires_at"] == iso_expired_at

    delete_api_keys(api_client, api_key_id)

#test sending expires_at as iso datetime
def test_verify_user_can_create_keys_with_iso_expiration_time(api_client):
    api_keys_name = "Postman testing key"
    expired_future_dt = (datetime.now() + timedelta(hours=3))
    # send expired_at in request as iso datetime format
    datetime_expired_at = expired_future_dt.isoformat(timespec="seconds")
    # expected to get expired_at in response in ISO format. dropping the microseconds
    iso_expired_at = expired_future_dt.isoformat(timespec="seconds")

    create_api_key_payload = {
        "name": f"{api_keys_name}",
        "expires_at": f"{datetime_expired_at}"
    }

    created_keys_json = api_client.post_json(API_KEYS_POST_ENDPOINT, create_api_key_payload)
    api_key_id = created_keys_json["id"]

    assert created_keys_json["expires_at"] == iso_expired_at

    delete_api_keys(api_client, api_key_id)


#test invalid timestamp string in 'expires_at': past time, now().
# TODO: bug to report: the app enables creating api-keys with past expired_at time.
#  Allowing the creation of an API key that is already expired at the moment of generation is a missing input validation defect, not a standard practice. and only when trying to use it we get error:
#  {
#   "error": {
#     "code": "INVALID_CREDENTIALS",
#     "message": "Invalid API key",
#     "details": []
#   }
#  Why create it in the first place? should fail the creation req

#test fail sending 'expires_at' with invalid timestamp string, like: plain text, empty-string:
@pytest.mark.parametrize(("invalid_expiration_at", "expected_err_msg"), [
    ("plain-text", "Input should be a valid datetime or date, invalid character in year"),
    ("123456789"*3, "Input should be a valid datetime or date, invalid date separator, expected `-`"),
    ("", "Input should be a valid datetime or date, input is too short")])
def test_fail_create_keys_with_invalid_expiration_time(api_client, invalid_expiration_at, expected_err_msg):
    api_keys_name = "Postman testing key"

    create_api_key_payload = {
        "name": f"{api_keys_name}",
        "expires_at": f"{invalid_expiration_at}"
    }

    created_keys_error = api_client.post_json(API_KEYS_POST_ENDPOINT, create_api_key_payload, expected_status_code=422)
    verify_error_response(created_keys_error, "VALIDATION_ERROR", "Request validation failed",
                          [
                              {
                                  "loc": [
                                      "body",
                                      "expires_at"
                                  ],
                                  "msg": f"{expected_err_msg}",
                                  "type": "datetime_from_date_parsing"
                              }])

#negative
# failed without name, or empty string and when over 100 characters (limit is 1-100 chars)
@pytest.mark.parametrize(("invalid_key_name", "expected_err_msg", "expected_err_type"), [
    ("k"*101, 'String should have at most 100 characters', 'string_too_long'),
    ("", 'String should have at least 1 character', 'string_too_short' )])
def test_fail_create_keys_with_invalid_name(api_client, invalid_key_name, expected_err_msg, expected_err_type):

    create_api_key_payload = {
        "name": f"{invalid_key_name}",
    }

    created_keys_error = api_client.post_json(API_KEYS_POST_ENDPOINT, create_api_key_payload, expected_status_code=422)
    verify_error_response(created_keys_error, "VALIDATION_ERROR", "Request validation failed",
                          [
                              {
                                  "loc": [
                                      "body",
                                      "name"
                                  ],
                                  "msg": f"{expected_err_msg}",
                                  "type": f"{expected_err_type}"
                              }])

def test_fail_create_api_keys_when_user_unauthenticated(unauthenticated_api_client):
    create_api_key_payload = {
        "name": f"API Keys for testing",
    }
    err_response = unauthenticated_api_client.post_json(API_KEYS_POST_ENDPOINT, create_api_key_payload, expected_status_code=401)
    verify_error_response(err_response, "AUTHENTICATION_REQUIRED", "Authentication required")
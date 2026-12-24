import pytest

from configs.settings import endpoints
from helpers.applications_helper import convert_iso_fields_to_datetime, application_all_keys, \
    convert_db_application_to_response_format, get_dummy_application_full_payload
from helpers.datetime_helper import convert_iso_to_datetime
from helpers.response_comperator_helper import is_response_content_equals_request_payload

endpoint = endpoints["applications"]["get"]["applications"]

#test regular full payload
def test_verify_user_can_update_occupied_fields_in_application(api_client, created_full_payload_application):
    created_application_id = created_full_payload_application["id"]
    updated_full_payload = {
        "company_name": "UPDATED company_name",
        "role_title": "UPDATED role_title",
        "status": "final_stage",      # updated from "applied"
        "location": "UPDATED location",
        "remote_type": "on_site",    # updated from "remote"
        "salary_range": "$500,000k - $700,000k",
        "job_url": "https://example.com/jobs/UPDATED",
        "description": "UPDATED description",
        "notes": "UPDATED notes",
        "next_action": "UPDATED next_action",
        "next_action_at": "2030-07-03 11:12:45", # updated from "2028-06-03 10:00:00"
        "applied_at": "2020-04-12 16:22:31"      # updated from "2026-06-03 10:00:00"
    }
    response_body = api_client.patch_json(f"{endpoint}/{created_application_id}", updated_full_payload)
    assert is_response_content_equals_request_payload(response_body, updated_full_payload)

#test regular partial payload - updating with new data already valued keys

def test_verify_user_can_partially_update_occupied_fields_in_application(api_client, sql_client, created_full_payload_application):
    created_application_id = created_full_payload_application["id"]
    updated_partial_payload = {
        "status": "final_stage",      # updated from "applied"
        "remote_type": "on_site",    # updated from "remote"
        "salary_range": "$500,000k - $700,000k",
        "description": "UPDATED description",
        "notes": "UPDATED notes",
        "next_action_at": "2030-07-03 11:12:45", # updated from "2028-06-03 10:00:00"
    }
    response_body = api_client.patch_json(f"{endpoint}/{created_application_id}", updated_partial_payload)
    res_body_datetime_format = convert_iso_fields_to_datetime(response_body)

    assert res_body_datetime_format["updated_at"] > convert_iso_to_datetime(created_full_payload_application["updated_at"])

    expected_updated_res = convert_iso_fields_to_datetime(created_full_payload_application.copy())
    expected_updated_res.update(updated_partial_payload)
    expected_updated_res["updated_at"] = res_body_datetime_format["updated_at"]

    assert expected_updated_res == res_body_datetime_format

    #check data validity in DB:
    db_apps = sql_client.execute_query(f"""
        SELECT {application_all_keys}
        FROM job_applications
        WHERE id={created_application_id}
        """)

    db_app = db_apps[0]
    convert_db_application_to_response_format(db_app)
    assert convert_iso_fields_to_datetime(db_app) == expected_updated_res



#test regular partial payload - updating with null already occupied fields
def test_verify_user_can_update_occupied_fields_to_null_in_application(api_client, created_full_payload_application):
    created_application_id = created_full_payload_application["id"]
    updated_payload = {
        "company_name": "UPDATED company_name",
        "role_title": "UPDATED role_title",
        "status": "final_stage",  # updated from "applied". NOTE:status cannot be null by requirements(by swagger docs)
        "location": None,
        "remote_type": None,  # updated from "remote"
        "salary_range": None,
        "job_url": None,
        "description": None,
        "notes": None,
        "next_action": None,
        "next_action_at": None,  # updated from "2028-06-03 10:00:00"
        "applied_at": None  # updated from "2026-06-03 10:00:00"
    }
    response_body = api_client.patch_json(f"{endpoint}/{created_application_id}", updated_payload)
    assert is_response_content_equals_request_payload(response_body, updated_payload)

#test regular partial payload - updating non valued keys(with null in db) - with new data
def test_verify_user_can_update_null_fields_in_application(api_client, created_minimal_payload_application):
    created_application_id = created_minimal_payload_application["id"]
    updated_payload = {
        "company_name": "UPDATED company_name",
        "role_title": "UPDATED role_title",
        #These following fields are updated from "null" valued in server
        "status": "final_stage",
        "location": "UPDATED location",
        "remote_type": "on_site",
        "salary_range": "$500,000k - $700,000k",
        "job_url": "https://example.com/jobs/UPDATED",
        "description": "UPDATED description",
        "notes": "UPDATED notes",
        "next_action": "UPDATED next_action",
        "next_action_at": "2030-07-03 11:12:45",
        "applied_at": "2020-04-12 16:22:31"
    }
    response_body = api_client.patch_json(f"{endpoint}/{created_application_id}", updated_payload)
    assert is_response_content_equals_request_payload(response_body, updated_payload)

#TODO: Check DB for data accuracy

# test empty payload

#test payload with non-existing/invalid keys - server ignores bad keys and updates the good keys
@pytest.mark.parametrize(("valid_key", "invalid_key"),[
    ("notes", "NOTE"), ("status", ""), ("company_name", "non-existing-key"), ("next_action_at", "next_action_in")
])
def test_verify_invalid_fields_in_update_application_req_are_ignored(api_client, sql_client, created_full_payload_application,
                                                                     valid_key, invalid_key):
    created_application_id = created_full_payload_application["id"]
    req_payload = get_dummy_application_full_payload()
    value = req_payload.pop(valid_key)
    req_payload[invalid_key] = value

    response_body = api_client.patch_json(f"{endpoint}/{created_application_id}", req_payload)
    assert invalid_key not in response_body
    assert valid_key in response_body
    assert created_full_payload_application == response_body



# test cannot updated db inaccessible fields: id, update_at, created_at

#test update non-datetime format (iso) sent

#update non-existing id app/missing id in req
#send 2 requests one after the other - validate the latest is the final update
#update non-existing enums(remote type, status)
#try update extra fields in db (id, created at updated at)
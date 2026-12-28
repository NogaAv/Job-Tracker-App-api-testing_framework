from datetime import datetime

import pytest

from configs.settings import endpoints
from helpers.applications_helper import convert_iso_fields_to_datetime, application_all_keys, \
    convert_db_application_to_response_format, get_dummy_application_full_payload, create_application, \
    delete_application, apps_status_list, apps_remote_type_list, get_dummy_application_minimal_payload, \
    get_dummy_application_default_payload
from helpers.datetime_helper import convert_iso_to_datetime
from helpers.error_helper import verify_error_response
from helpers.response_comperator_helper import is_response_content_equals_request_payload, extra_db_fields

endpoint = endpoints["applications"]["patch"]["applications"]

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

    #check data validity in DB:
    db_apps = sql_client.execute_query(f"""
        SELECT {application_all_keys}
        FROM job_applications
        WHERE id={created_application_id}
        """)

    db_app = db_apps[0]
    convert_db_application_to_response_format(db_app)
    assert invalid_key not in db_app
    assert created_full_payload_application == db_app


# test cannot updated db inaccessible fields: id, update_at, created_at - server ignores these fields and updates the rest
@pytest.mark.parametrize("req_payload", [
# req containing all 3 extra unpalatable db fields plus another updatable field
{
  "location": "Tel Aviv",
  "id": "9000000",
  "updated_at": f"{datetime.now()}",
  "created_at": f"{datetime.now()}"
},
# req containing only 3 extra unpalatable db fields
{
    "id": "-1",
    "updated_at": f"{datetime.now()}",
    "created_at": f"{datetime.now()}"
}
])
def test_user_cannot_update_db_inaccessible_fields(api_client, created_application, req_payload):
    created_application_id = created_application["id"]
    created_application_updated_at = created_application["updated_at"]
    created_application_created_at = created_application["created_at"]

    response_body = api_client.patch_json(f"{endpoint}/{created_application_id}", req_payload)
    assert response_body["id"] == created_application_id
    assert response_body["created_at"] == created_application_created_at

    #checks if req sent as test has also updatable field, in that case assert the updated_at field was updated as expected:
    if req_payload.keys() > extra_db_fields:
        assert response_body["updated_at"] > convert_iso_to_datetime(created_application["updated_at"])
    else:
        assert response_body["updated_at"] == created_application_updated_at

#test update non-datetime format (iso) sent  -> All updatable time fields have no server check for validity of content. so even alpha str can be sent
# Maybe report as BUG?

#update non-existing id app/missing id in req  - returns 404 Not Found error
@pytest.mark.parametrize("bad_id", [-3, 9000000])
def test_fail_update_non_existing_application_id(api_client, bad_id):
    payload = {"location": "Tel Aviv"}
    response_body = api_client.patch_json(f"{endpoint}/{bad_id}", payload, expected_status_code=404)
    verify_error_response(response_body,"NOT_FOUND", "Application not found")

def test_fail_update_deleted_application(api_client, sql_client):
    #create application
    created_application = create_application(api_client)
    # get the id
    app_id = created_application["id"]
    #delete the application
    delete_application(api_client, app_id)
    #assert fail on trying to update it
    payload = {"location": "Tel Aviv"}
    response_body = api_client.patch_json(f"{endpoint}/{app_id}", payload, expected_status_code=404)
    verify_error_response(response_body, "NOT_FOUND", "Application not found")

#send 2 requests consecutively one after the other - validate the latest is the final update
@pytest.mark.parametrize("update_payloads_list", [[get_dummy_application_minimal_payload(),
                                             get_dummy_application_default_payload(),
                                             get_dummy_application_full_payload(),
                                            {
                                                "next_action_at": "2028-06-03 10:00:00",
                                                "applied_at": "2026-06-03 10:00:00"
                                            }
                                            ]])
def test_verify_user_can_update_application_consecutively(api_client, created_full_payload_application, update_payloads_list):
    app_id = created_full_payload_application["id"]
    payload_current_update = created_full_payload_application.copy()

    for payload in update_payloads_list:
        response_body = api_client.patch_json(f"{endpoint}/{app_id}", payload)
        payload_current_update.update(payload)
        assert convert_iso_fields_to_datetime(response_body) == convert_iso_fields_to_datetime(payload_current_update)


#update non-existing enums(remote type, status)
@pytest.mark.parametrize("updated_payload", [{
        "company_name": "Acme Corp",
        "role_title": "API Test Engineer",
        "status": "doesn't exist",
        "location": "Remote",
        "remote_type": "doesn't exist",
        "salary_range": "$100k - $130k",
        "job_url": "https://example.com/jobs/api-test-engineer",
        "description": "Full time remote job of automation testing saas api",
        "notes": "Submitted through company careers page.",
        "next_action": "Follow up with recruiter",
        "next_action_at": "2027-06-03 10:00:00",
        "applied_at": "2026-06-03 10:00:00"
    },
    {   "company_name": "Acme Corp",
        "role_title": "API Test Engineer",
        "status": "doesn't exist"
    },
    {   "company_name": "Acme Corp",
        "role_title": "API Test Engineer",
        "remote_type": "doesn't exist"}
])
def test_fail_update_application_with_invalid_status_or_remotetype_option(api_client, created_application, updated_payload):

    app_id = created_application["id"]
    error_response = api_client.patch_json(f"{endpoint}/{app_id}", updated_payload, expected_status_code=422)
    expected_error_details = []
    if "status" in updated_payload and updated_payload["status"] not in apps_status_list:
        expected_error_details.append({
            "loc":["body","status"],"msg":"Input should be \'potential\', \'applied\', \'in_progress\', \'final_stage\', \'hired\', \'rejected\' or \'withdrawn\'","type":"enum"})

    if "remote_type" in updated_payload and updated_payload["remote_type"] not in apps_remote_type_list:
        expected_error_details.append({
            "loc":["body","remote_type"],"msg":"Input should be \'remote\', \'hybrid\' or \'on_site\'","type":"enum"})

    verify_error_response(error_response, "VALIDATION_ERROR", "Request validation failed", expected_error_details )


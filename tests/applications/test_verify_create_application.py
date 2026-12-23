import pytest

from configs.settings import endpoints
from helpers.applications_helper import create_application, apps_status_list, apps_remote_type_list, \
    application_response_extra_keys, application_all_keys, convert_db_application_to_response_format, \
    delete_application, get_endpoint
from helpers.datetime_helper import convert_datetime_to_iso
from helpers.error_helper import verify_error_response
from helpers.math_helper import is_int_number

endpoint = endpoints["applications"]["get"]["applications"]

@pytest.mark.parametrize("request_payload", [
    {
        "company_name": "Acme Corp",
        "role_title": "API Test Engineer",
        "status": "applied",
        "location": "Remote",
        "remote_type": "remote",
        "salary_range": "$100k - $130k",
        "job_url": "https://example.com/jobs/api-test-engineer",
        "description": "Full time remote job of automation testing saas api",
        "notes": "Submitted through company careers page.",
        "next_action": "Follow up with recruiter",
        "next_action_at": "2027-06-03 10:00:00",
        "applied_at": "2026-06-03 10:00:00"
    },
    {
        "company_name": "Acme Corp",
        "role_title": "API Test Engineer"
    }

])
def test_verify_create_application(api_client, sql_client, request_payload):
    created_application = create_application(api_client, request_payload)

    assert len(created_application.keys()) == 15
    assert "id" in created_application
    assert is_int_number(created_application["id"])

    # Combine payload.keys() with extra keys added in response_body set to get a new expected set:
    expected_response_keys = request_payload.keys() | application_response_extra_keys
    assert expected_response_keys.issubset(created_application.keys())

    assert created_application["status"] in apps_status_list
    if "status" not in request_payload:
        assert created_application["status"] == "potential"
    if "remote_type" in request_payload:
        assert created_application["remote_type"] in apps_remote_type_list

    payload_iso_format = request_payload
    if "next_action_at" in payload_iso_format:
        payload_iso_format["next_action_at"] = convert_datetime_to_iso(request_payload["next_action_at"])
    if "applied_at" in payload_iso_format:
        payload_iso_format["applied_at"] = convert_datetime_to_iso(request_payload["applied_at"])

    for k, v in payload_iso_format.items():
        assert created_application[k] == payload_iso_format[k]

    # Checking application created in DB as expected:
    app_id = created_application["id"]
    db_apps_result = sql_client.execute_query(
        f"""
            SELECT {application_all_keys()}
            FROM job_applications
            WHERE id='{app_id}'
            """)

    db_app = convert_db_application_to_response_format(db_apps_result[0])
    assert len(db_apps_result) == 1

    for k, v in payload_iso_format.items():
        assert payload_iso_format[k] == db_app[k]

    delete_application(api_client, app_id)

# 'company_name' and 'role_title' - are required fields to send in request for creating application
@pytest.mark.parametrize("request_payload", [
    {
        "company_name": "Acme Corp",
    },
    {
        "role_title": "API Test Engineer"
    },
    {},
    {   "status": "applied",
        "location": "Remote",
        "remote_type": "remote",
        "salary_range": "$100k - $130k",
        "job_url": "https://example.com/jobs/api-test-engineer",
        "description": "Full time remote job of automation testing saas api",
        "notes": "Submitted through company careers page.",
        "next_action": "Follow up with recruiter",
        "next_action_at": "2027-06-03 10:00:00",
        "applied_at": "2026-06-03 10:00:00"
    }
])
def test_fail_create_application_with_missing_required_fields(api_client, request_payload):
    #422  Error: Unprocessable Content
    error_response = api_client.post_json(get_endpoint, request_payload, expected_status_code=422)
    expected_error_details = []
    if "company_name" not in request_payload:
        expected_error_details.append({
        "loc": [
          "body",
          "company_name"
        ],
        "msg": "Field required",
        "type": "missing"
      })
    if "role_title" not in request_payload:
        expected_error_details.append({
        "loc": [
          "body",
          "role_title"
        ],
        "msg": "Field required",
        "type": "missing"
      })

    verify_error_response(error_response, "VALIDATION_ERROR", "Request validation failed", expected_error_details )

@pytest.mark.parametrize("request_payload", [{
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
def test_fail_create_application_with_invalid_status_or_remotetype_option(api_client, request_payload):
    #422  Error: Unprocessable Content
    error_response = api_client.post_json(get_endpoint, request_payload, expected_status_code=422)
    expected_error_details = []
    if "status" in request_payload and request_payload["status"] not in apps_status_list:
        expected_error_details.append({
            "loc":["body","status"],"msg":"Input should be \'potential\', \'applied\', \'in_progress\', \'final_stage\', \'hired\', \'rejected\' or \'withdrawn\'","type":"enum"})

    if "remote_type" in request_payload and request_payload["remote_type"] not in apps_remote_type_list:
        expected_error_details.append({
            "loc":["body","remote_type"],"msg":"Input should be \'remote\', \'hybrid\' or \'on_site\'","type":"enum"})

    verify_error_response(error_response, "VALIDATION_ERROR", "Request validation failed", expected_error_details )
    error_response = api_client.post_json(get_endpoint, request_payload, expected_status_code=422)




#TODO: This is bug: This test will fail because the server doesn't check for time validity
# def test_fail_create_application_with_invalid_timestamp_fields(api_client):
#     invalid_timestamps_payload = {
#         "company_name": "Acme Corp",
#         "role_title": "API Test Engineer",
#         "next_action_at": "2000-06-03 10:00:00",   # past time
#         "applied_at": "2070-06-03 10:00:00"        # future time
#     }
#     api_client.post_json(get_endpoint, payload=invalid_timestamps_payload, expected_status_code=422)



# Passing request body with invalid data in json. e.g: int as value instead of string
@pytest.mark.parametrize(("request_payload", "bad_field_name"),
                         [
                            ({
                               "company_name": "Acme Corp",
                               "role_title": 32 },
                             "role_title")
                             ,
                            ({
                                "company_name": 85.3333,
                                "role_title": "API Test Engineer" },
                             "company_name")]
)
def test_fail_create_application_with_bad_json_data(api_client, sql_client, request_payload, bad_field_name):
    # 422  Error: Unprocessable Content
    error_response = api_client.post_json(get_endpoint, request_payload, expected_status_code=422)
    expected_error_details = [ {
        "loc": [
          "body",
            f"{bad_field_name}"
        ],
        "msg": "Input should be a valid string",
        "type": "string_type"
      }]
    verify_error_response(error_response, "VALIDATION_ERROR", "Request validation failed", expected_error_details)



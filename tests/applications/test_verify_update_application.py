from configs.settings import endpoints
from helpers.applications_helper import create_application, get_dummy_application_full_payload, \
    get_converted_iso_fields_to_datetime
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

def test_verify_user_can_partially_update_occupied_fields_in_application(api_client, created_full_payload_application):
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
    res_body_datetime_format = get_converted_iso_fields_to_datetime(response_body)

    for k, v in created_full_payload_application.items():
        if k in updated_partial_payload:
            assert res_body_datetime_format[k] == updated_partial_payload[k]
        else:
            if k == "updated_at":
                assert res_body_datetime_format[k] > convert_iso_to_datetime(created_full_payload_application[k])
            else:
                assert response_body[k] == created_full_payload_application[k]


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

#test payload with non-existing/invalid keys
#test update non-datetime format (iso) sent

#update non-existing id app/missing id in req
#send 2 requests one after the other - validate the latest is the final update
#update non-existing enums(remote type, status)
#try update extra fields in db (id, created at updated at)
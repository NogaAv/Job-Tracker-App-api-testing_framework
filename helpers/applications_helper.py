from configs.settings import endpoints
from helpers.datetime_helper import convert_iso_to_datetime, has_datetime_format, clean_ms_from_datetime_format, \
    convert_datetime_to_iso, is_iso_datetime
from enum import Enum

get_endpoint = endpoints["applications"]["get"]["applications"]
application_all_expected_keys = {"company_name", "role_title", "status", "location",
                             "remote_type", "salary_range", "job_url", "description", "notes",
                             "next_action", "next_action_at", "applied_at", "id", "created_at", "updated_at"}

application_all_keys = "applied_at, company_name, created_at, description, id, \
           job_url, location, next_action, next_action_at, notes, \
           remote_type, role_title, salary_range, status, updated_at"

# These 3 keys are not sent in request, but added in DB and in the response returned
application_response_extra_keys = {"id", "created_at", "updated_at"}

class AppsStatus(Enum):
    potential = 0
    applied= 1
    in_progress = 2
    final_stage = 3
    hired = 4
    rejected = 5
    withdrawn = 6
    Default = 0

apps_status_list = [s.name for s in AppsStatus]

class AppsRemoteTypes(Enum):
    remote = 0
    hybrid = 1
    on_site = 2

apps_remote_type_list = [t.name for t in AppsRemoteTypes]

#server returns response with 3 added fields from DB: 'id', 'created_at', 'updated_at'
def create_application(api_client, payload=None):
    if not payload:
        payload = build_create_application_payload()

    created_application_json = api_client.post_json(get_endpoint, payload)
    return created_application_json


def build_create_application_payload(**overrides):
    payload = get_dummy_application_default_payload()
    payload.update(overrides)
    return payload

#TODO:
#Note:This will fail in case the app was already deleted. When used in conftest make sure the test using the fixture (like create_application) does not delete the application and then when returned to yield in the fixture will attemp to delete again and fail - add try-catch or log-error
def delete_application(api_client, app_id):
    res = api_client.delete(f"{get_endpoint}/{app_id}")
    return res

def get_application_by_id(api_client, app_id, expected_status_code=200):
    response_body = api_client.get_json(f"{get_endpoint}/{app_id}", expected_status_code=expected_status_code)
    return response_body


#Converts an application dictionary as returned in response, to application dictionary as stored in sqlite DB
def convert_response_application_to_db_format(app_dict: dict)-> dict:
    if "applied_at" in app_dict and app_dict["applied_at"]:
        app_dict["applied_at"] = convert_iso_to_datetime(app_dict["applied_at"])
    if "created_at" in app_dict and app_dict["created_at"]:
        app_dict["created_at"] = convert_iso_to_datetime(app_dict["created_at"])
    if "next_action_at" in app_dict and app_dict["next_action_at"]:
        app_dict["next_action_at"] = convert_iso_to_datetime(app_dict["next_action_at"])
    if "updated_at" in app_dict and app_dict["updated_at"]:
        app_dict["updated_at"] = convert_iso_to_datetime(app_dict["updated_at"])
    if "remote_type" in app_dict and app_dict["remote_type"]:
        app_dict["remote_type"] = app_dict["remote_type"].upper()
    if "status" in app_dict and app_dict["status"]:
        app_dict["status"] = app_dict["status"].upper()
    return app_dict

def convert_db_application_to_response_format(db_app: dict) ->dict:
    if "applied_at" in db_app and db_app["applied_at"]:
        db_app["applied_at"] = convert_datetime_to_iso(db_app["applied_at"])
    if "created_at" in db_app and db_app["created_at"]:
        db_app["created_at"] = convert_datetime_to_iso(db_app["created_at"])
    if "next_action_at" in db_app and db_app["next_action_at"]:
        db_app["next_action_at"] = convert_datetime_to_iso(db_app["next_action_at"])
    if "updated_at" in db_app and db_app["updated_at"]:
        db_app["updated_at"] = convert_datetime_to_iso(db_app["updated_at"])
    if "remote_type" in db_app and db_app["remote_type"]:
        db_app["remote_type"] = db_app["remote_type"].lower()
    if "status" in db_app and db_app["status"]:
        db_app["status"] = db_app["status"].lower()
    return db_app

def convert_iso_fields_to_datetime(app_payload: dict) ->dict:
    if "applied_at" in app_payload and is_iso_datetime(app_payload["applied_at"]):
        app_payload["applied_at"] = convert_iso_to_datetime(app_payload["applied_at"])
    if "next_action_at" in app_payload and is_iso_datetime(app_payload["next_action_at"]):
        app_payload["next_action_at"] = convert_iso_to_datetime(app_payload["next_action_at"])
    if "created_at" in app_payload and is_iso_datetime(app_payload["created_at"]):
        app_payload["created_at"] = convert_iso_to_datetime(app_payload["created_at"])
    if "updated_at" in app_payload and is_iso_datetime(app_payload["updated_at"]):
        app_payload["updated_at"] = convert_iso_to_datetime(app_payload["updated_at"])
    return app_payload



def clean_ms_from_datetime_format_in_db_app(db_app):
    for k, v in db_app.items():
        db_app[k] = clean_ms_from_datetime_format(db_app[k])
    return db_app

# validates response contains paginated data in the expected structure
def verify_get_paginated_applications_response(items_result_dict):
    assert isinstance(items_result_dict, dict)
    result_keys = items_result_dict.keys()
    assert len(result_keys) == 4
    assert 'items' in result_keys
    assert isinstance(items_result_dict["items"], list)
    assert 'total' in result_keys
    assert isinstance(items_result_dict["total"], int)
    assert 'limit' in result_keys
    assert isinstance(items_result_dict["limit"], int)
    assert 'offset' in result_keys
    assert isinstance(items_result_dict["offset"], int)


# def application_all_keys():
#     return "applied_at, company_name, created_at, description, id, \
#            job_url, location, next_action, next_action_at, notes, \
#            remote_type, role_title, salary_range, status, updated_at"

def get_dummy_application_full_payload():
    return {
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
        "next_action_at": "2028-06-03 10:00:00",
        "applied_at": "2026-06-03 10:00:00"
    }

def get_dummy_application_minimal_payload():
    return {
        "company_name": "Acme Corp",
        "role_title": "API Test Engineer",
    }

def get_dummy_application_default_payload():
    return {
        "company_name": "Acme Corp",
        "job_url": "https://example.com/jobs/api-test-engineer",
        "location": "Remote",
        "next_action": "Follow up with recruiter",
        "notes": "Submitted through company careers page.",
        "remote_type": "remote",
        "role_title": "API Test Engineer",
        "salary_range": "$100k - $130k",
        "status": "applied"
    }
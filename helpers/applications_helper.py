from helpers.datetime_helper import convert_iso_to_datetime

application_expected_keys = {"company_name", "role_title", "status", "location",
                             "remote_type", "salary_range", "job_url", "description", "notes",
                             "next_action", "next_action_at", "applied_at", "id", "created_at", "updated_at"}

#Converts an application dictionary as returned in response, to application dictionary as stored in sqlite DB
def convert_response_application_to_db_application(app_dict):
    if app_dict["applied_at"]:
        app_dict["applied_at"] = convert_iso_to_datetime(app_dict["applied_at"])
    if app_dict["created_at"]:
        app_dict["created_at"] = convert_iso_to_datetime(app_dict["created_at"])
    if app_dict["next_action_at"]:
        app_dict["next_action_at"] = convert_iso_to_datetime(app_dict["next_action_at"])
    if app_dict["updated_at"]:
        app_dict["updated_at"] = convert_iso_to_datetime(app_dict["updated_at"])

    if app_dict["remote_type"]:
        app_dict["remote_type"] = app_dict["remote_type"].upper()
    if app_dict["status"]:
        app_dict["status"] = app_dict["status"].upper()

    return app_dict

# validates response contains paginated data in the expected structure
def verify_paginated_applications_response(items_result_dict):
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


def application_all_keys():
    return "applied_at, company_name, created_at, description, id, \
           job_url, location, next_action, next_action_at, notes, \
           remote_type, role_title, salary_range, status, updated_at"

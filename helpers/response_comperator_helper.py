import copy

from helpers.datetime_helper import convert_iso_to_datetime

#This 3 fields which returned in response are taken from db and added by server to every response
extra_db_fields = {"id", "created_at", "updated_at"}

#3 fields added in db and in response are: id, created_at, updated_at
def is_response_content_equals_request_payload(res, req_payload):
    response = copy.deepcopy(res)
    response.pop("id")
    response.pop("created_at")
    response.pop("updated_at")
    if "applied_at" in response:
        response["applied_at"] = convert_iso_to_datetime(response["applied_at"])
    if "next_action_at" in response:
        response["next_action_at"] = convert_iso_to_datetime(response["next_action_at"])
    return response == req_payload
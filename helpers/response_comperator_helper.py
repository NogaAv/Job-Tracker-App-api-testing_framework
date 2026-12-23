from helpers.datetime_helper import convert_iso_to_datetime


#3 fields added in db and in response are: id, created_at, updated_at
def is_response_content_equals_request_payload(response, req_payload):
    response.pop("id")
    response.pop("created_at")
    response.pop("updated_at")
    if "applied_at" in response:
        response["applied_at"] = convert_iso_to_datetime(response["applied_at"])
    if "next_action_at" in response:
        response["next_action_at"] = convert_iso_to_datetime(response["next_action_at"])
    return response == req_payload
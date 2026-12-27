from configs.settings import endpoints
from helpers.error_helper import verify_error_response

endpoint = endpoints["applications"]["get"]["applications"]

#get when user not authenticated - add to auth folder
def test_fail_get_application_with_unauthentic_user(created_application, unauthenticated_api_client):
   # created app with authenticated client
    app_id = created_application["id"]
   # sending the request with unauthenticated client
    response_body = unauthenticated_api_client.get_json(f"{endpoint}/{app_id}", expected_status_code=401)
    verify_error_response(response_body, "AUTHENTICATION_REQUIRED", "Authentication required")

def test_fail_get_applications_with_unauthentic_user(created_application, unauthenticated_api_client):
   # sending the request with unauthenticated client
    response_body = unauthenticated_api_client.get_json(f"{endpoint}", expected_status_code=401)
    verify_error_response(response_body, "AUTHENTICATION_REQUIRED", "Authentication required")
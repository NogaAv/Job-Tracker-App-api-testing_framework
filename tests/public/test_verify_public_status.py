import pytest
from configs.settings import APP_NAME, API_VERSION, SERVER_ENVIRONMENT, endpoints
from helpers.datetime_helper import iso_datetime_body_vs_header_comparator


@pytest.mark.tcid("001")
def test_verify_public_status(unauthenticated_api_client):
    # make the http call
    endpoint = endpoints["public"]["get"]["status"]
    response = unauthenticated_api_client.get(endpoint)
    response_body = response.json()

    # verify response body
    assert len(response_body.keys()) == 4, f"The number of keys expected is 4 but the actual number of keys is {len(response_body.keys())}"
    assert response_body["app_name"] == APP_NAME, \
        f"Failed to return valid 'app_name' value in body. Expected value: {APP_NAME}, actual value: {response_body["app_name"]}"
    assert response_body["api_version"] == API_VERSION, \
        f"Failed to return valid 'api_version' value in body. Expected value: {API_VERSION}, actual value: {response_body["api_version"]}"
    assert response_body["environment"] == SERVER_ENVIRONMENT, \
        f"Failed to return valid 'environment' value in body. Expected value: {SERVER_ENVIRONMENT}, actual value: {response_body["environment"]}"
    assert response_body["server_time"], \
        f"Failed to return 'server_time' value in body. Expected Date-Time string value, but returned Empty or NULL"
    iso_datetime_body_vs_header_comparator(response, "server_time" )



import pytest
import requests
from configs.settings import BASE_URL, APP_NAME, API_VERSION, SERVER_ENVIRONMENT


def test_verify_public_status():

    # make the call
    endpoint = f"{BASE_URL}/api/v1/public/status"
    response = requests.get(endpoint)

    # verify status code
    status_code = response.status_code
    assert status_code == 200, f"GET call for /api/v1/public/status endpoint failed to return expected status code 200. Actual status: {status_code}"

    # verify response body
    response_body = response.json()
    assert response_body["app_name"] == APP_NAME, f"Failed to return valid 'app_name' value in body. Expected value: {APP_NAME}, actual value: {response_body["app_name"]}"
    assert response_body["api_version"] == API_VERSION, f"Failed to return valid 'api_version' value in body. Expected value: {API_VERSION}, actual value: {response_body["api_version"]}"
    assert response_body["environment"] == SERVER_ENVIRONMENT, f"Failed to return valid 'environment' value in body. Expected value: {SERVER_ENVIRONMENT}, actual value: {response_body["environment"]}"
    assert response_body["server_time"], f"Failed to return 'server_time' value in body. Expected Date-Time string value, but returned Empty or NULL"

# TODO: Add check for date-time string validity

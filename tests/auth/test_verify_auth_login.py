import pytest

from clients.api_client import APIClient
from helpers.applications_helper import get_endpoint
from helpers.auth_helper import login_user
from configs.settings import DEFAULT_USER_EMAIL, DEFAULT_USER_PASSWORD, endpoints
from helpers.error_helper import verify_error_response


@pytest.mark.tcid("003")
def test_verify_user_can_login_with_valid_credentials():

    response = login_user(email=DEFAULT_USER_EMAIL, password=DEFAULT_USER_PASSWORD)

    # Testing response headers:
    response_headers = response.headers
    # assert isinstance(response_headers["access-control-allow-credentials"], bool)
    # assert response_headers["access-control-allow-credentials"] == True
    assert isinstance(response_headers["x-ratelimit-limit"], str)
    assert isinstance(response_headers["x-ratelimit-remaining"], str)
    x_ratelimit_limit = int(response_headers["x-ratelimit-limit"])
    x_ratelimit_remaining = int(response_headers["x-ratelimit-remaining"])
    assert x_ratelimit_limit > x_ratelimit_remaining > 0
    assert int(response_headers["x-ratelimit-reset"]) > 0

    # Testing response body:
    response_body = response.json()
    assert response_body["access_token"], f"Access token is required, but got {response_body['access_token']}"
    assert response_body["token_type"] == "bearer", "Token type is required"
    assert response_body["expires_in"], f"Expires in is required, but got {response_body['expires_in']}"
    assert isinstance(response_body["expires_in"], int), f"Expires in is required to be of type int, but got value {response_body['expires_in']}"
    assert response_body["user"], f"User is required, but got {response_body['user']}"
    assert isinstance(response_body["user"], dict), f"User is required to be of type dictionary, but got {response_body['user']}"
    assert response_body["user"]["id"], f"User id is required, but got {response_body['user']['id']}"
    assert response_body["user"]["email"] == DEFAULT_USER_EMAIL, f"User email is required, but got {response_body['user']['email']}"
    assert response_body["user"]["full_name"], f"User full name is required, but got {response_body['user']['full_name']}"
    assert response_body["user"]["role"], f"User role is required, but got {response_body['user']['role']}"
    assert response_body["user"]["is_active"], f"User is_active is required, but got {response_body['user']['is_active']}"
    assert isinstance(response_body["user"]["is_active"], bool), \
        f"User is_active is required to be of type bool, but got {response_body['user']['is_active']}"
    assert response_body["user"]["created_at"], f"User created at is required, but got {response_body['user']['created_at']}"
    assert response_body["user"]["updated_at"], f"User updated at is required, but got {response_body['user']['updated_at']}"


@pytest.mark.tcid("004")
def test_verify_user_login_fail_with_invalid_credentials(unauthenticated_api_client):
    endpoint = endpoints["auth"]["post"]["login"]
    payload = {
        "email": "not@exist.com",
        "password": "bad_password"
    }

    response_body = unauthenticated_api_client.post_json(endpoint, payload, expected_status_code=401)
    verify_error_response(response_body,"INVALID_CREDENTIALS", "Invalid email or password" )

#User should be able to log from different ip's - and therefore get new JWT on every login, even if not loged-out
@pytest.mark.parametrize("login_count", [3])
def test_verify_user_get_new_jwt_token_on_every_login(login_count ):

    jwt_tokens = []
    # login login_count times with same user+password of our default client
    for _ in range(login_count):
        api_default_client = APIClient()
        token = api_default_client.get_access_token()
        if token not in jwt_tokens:
            jwt_tokens.append(token)

    assert len(jwt_tokens) == login_count

    for token in jwt_tokens:
        headers = {'Authorization': f'Bearer {token}'}
        response_body = api_default_client.get_json(get_endpoint, headers=headers, expected_status_code=200)


# def test_fail_calls_when_JWT_key_expires(api_client)

#def test_login_exceeding_ratelimit(unauthenticated_api_client)





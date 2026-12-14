from clients.api_client import APIClient
from configs.settings import DEFAULT_USER_EMAIL, DEFAULT_USER_PASSWORD, endpoints

def login_user(email=DEFAULT_USER_EMAIL, password=DEFAULT_USER_PASSWORD):
    endpoint = endpoints["auth"]["post"]["login"]
    payload = {
        "email": email,
        "password": password
    }
    api_client = APIClient(authenticated=False)
    response = api_client.post(endpoint, payload, expected_status_code=200)
    return response

def get_access_token(email=DEFAULT_USER_EMAIL, password=DEFAULT_USER_PASSWORD):
    login_response = login_user(email, password)
    return login_response.json()["access_token"]
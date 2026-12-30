"""HTTP API client helpers for Job Tracker API tests.

Provides URL construction, status verification, authentication, and convenience
methods for GET, POST, PATCH, and DELETE requests.
"""

import requests
import logging

from configs.settings import DEFAULT_USER_EMAIL, DEFAULT_USER_PASSWORD, BASE_URL
from helpers.api_keys_helper import create_api_keys

logger = logging.getLogger(__name__)


def verify_status_code(endpoint, response, expected_status_code):
    """Verify that a response has the expected HTTP status code."""
    if response.status_code != expected_status_code:
        logger.warning(
            "Unexpected status for %s: expected %s, got %s, Response content, %s",
            endpoint, expected_status_code, response.status_code, response.content)
    else:
        logger.debug("Status code verified for %s: %s", endpoint, response.status_code)

    assert response.status_code == expected_status_code, \
        f"GET Failed to return expected status code: {expected_status_code}, \
        instead returned status code: {response.status_code}. URL: {endpoint}, Response: {response.content}"


def build_url(endpoint):
    """Build a full API URL from a relative endpoint."""
    return f"{BASE_URL}/{endpoint}"



class APIClient:
    """Send API requests and optionally authenticate before use."""

    def __init__(self, authenticated=True, api_keys_auth=False, email=DEFAULT_USER_EMAIL, password=DEFAULT_USER_PASSWORD):
        self.headers = {}
        self.authenticated = authenticated
        self.api_keys_auth = api_keys_auth
        self.valid_api_keys = None

        if authenticated:
            logger.info("Initializing authenticated API client for %s", email)
            access_token = self.login(email, password)
            self.headers["Authorization"] = f"Bearer {access_token}"
            self.user_id = self.get_user_profile()["id"]
        if api_keys_auth:
            self.api_keys_authenticate(email=email, password=password)
        else:
            logger.info("Initializing unauthenticated API client")

    def login(self, email=DEFAULT_USER_EMAIL, password=DEFAULT_USER_PASSWORD, endpoint="api/v1/auth/login"):
        """Authenticate with the API and return the access token."""
        logger.debug("Attempting login at %s as %s", endpoint, email)
        payload = {
            "email": email,
            "password": password
        }
        response = self.post_json(endpoint, payload, expected_status_code=200)
        return response["access_token"]

    def api_keys_authenticate(self, api_keys_name="API Testing Automation", email=DEFAULT_USER_EMAIL, password=DEFAULT_USER_PASSWORD, endpoint="api/v1/api-keys"):

        is_authenticated = self.authenticated
        # user must be authenticated in order to create api-keys:
        if not is_authenticated:
            access_token = self.login(email, password)
            self.headers["Authorization"] = f"Bearer {access_token}"
        #create new api keys with given name, and get the full key:
        keys_json = create_api_keys(self, api_keys_name)
        self.headers["X-API-Key"] = keys_json["api_key"]
        self.api_keys_auth = True
        self.valid_api_keys = keys_json
        if not is_authenticated:
            self.headers.pop("Authorization")
        return self


    def get_user_profile(self):
        if not self.authenticated:
            logger.error("Failed to call GET 'api/v1/users/me' - user is not authenticated")
            return None
        else:
            return self.get_json("api/v1/users/me")

    def get_user_id(self):
        user_profile = self.get_user_profile()
        return  user_profile["id"]

    # HTTP requests methods:
    def get(self, endpoint, params=None, headers=None, expected_status_code=200):
        """Send a GET request and return the response object."""
        headers = self.build_headers(headers)
        url = build_url(endpoint)
        logger.debug("GET %s , expecting status code: %s", url, expected_status_code)
        response = requests.get(url=url, params=params, headers=headers)
        logger.info("GET %s , returned status code: %s", url, response.status_code)
        verify_status_code(endpoint, response, expected_status_code)
        return response

    def get_json(self, endpoint, params=None, headers=None, expected_status_code=200):
        """Send a GET request and return the decoded JSON response."""
        return self.get(endpoint, params, headers, expected_status_code).json()

    def post(self, endpoint, payload, headers=None, expected_status_code=201):
        """Send a JSON POST request and return the response object."""
        url = build_url(endpoint)
        headers = self.build_headers(headers)
        logger.debug("POST %s , expecting status code: %s", url, expected_status_code)
        response = requests.post(url=url, json=payload, headers=headers)
        logger.info("POST %s , returned status code: %s", url, response.status_code)
        verify_status_code(endpoint, response, expected_status_code)
        return response

    def post_json(self, endpoint, payload, headers=None, expected_status_code=201):
        """Send a JSON POST request and return the decoded JSON response."""
        return self.post(endpoint, payload, headers, expected_status_code).json()

    def patch(self, endpoint, payload, headers=None, expected_status_code=200):
        headers = self.build_headers(headers)
        url = build_url(endpoint)
        logger.debug("PATCH %s , expecting status code: %s", url, expected_status_code)
        response = requests.patch(url, json=payload, headers=headers)
        logger.info("PATCH %s , returned status code: %s", url, response.status_code)
        verify_status_code(url, response, expected_status_code)
        return response

    def patch_json(self, endpoint, payload, headers=None, expected_status_code=200):
        """Send a JSON PATCH request and return the decoded JSON response."""
        return self.patch(endpoint, payload, headers, expected_status_code).json()

    def delete(self, endpoint, headers=None, expected_status_code=204):
        """Send a DELETE request and return the response object."""
        headers = self.build_headers(headers)
        url = build_url(endpoint)
        logger.debug("DELETE %s , expecting status code: %s", url, expected_status_code)
        response = requests.delete(url, headers=headers)
        logger.info("DELETE %s , returned status code: %s", url, response.status_code)
        verify_status_code(url, response, expected_status_code)
        return response

    def build_headers(self, headers):
        """Merge custom headers with authentication headers when enabled."""
        if self.authenticated or self.api_keys_auth:
            return {**self.headers, **(headers or {})}
        return headers

    def get_access_token(self):
        if self.authenticated:
            return self.headers["Authorization"].split(" ")[1]
        #unauthenticated user has no token
        return None

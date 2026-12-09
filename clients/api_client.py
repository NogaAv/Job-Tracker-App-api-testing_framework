import requests
import logging

from configs import settings
from configs.settings import DEFAULT_USER_EMAIL, DEFAULT_USER_PASSWORD

logger = logging.getLogger(__name__)

class APIClient:

    def __init__(self, authenticated=True, email=DEFAULT_USER_EMAIL, password=DEFAULT_USER_PASSWORD):
        self.headers = {}
        self.authenticated = authenticated

        if authenticated:
            access_token = self.login(email, password)
            self.headers["Authorization"] = f"Bearer {access_token}"

    def login(self, email, password):
   # TODO: Implement POST

# get
    #Syntax: requests.get(url, params={key: value}, args)
    def get(self, endpoint, params=None, headers=None, expected_status_code=200):
        response = requests.get(url=endpoint, params=params, headers=headers)
        self.verify_status_code(endpoint, response, expected_status_code)
        return response

    def get_json(self, endpoint, params=None, headers=None, expected_status_code=200):
        return self.get(endpoint, params, headers, expected_status_code).json()

# post
    def post(self, endpoint, payload, headers=None, expected_status_code=201):
    # TODO

# patch

# delete


    def verify_status_code(self, endpoint, response, expected_status_code):

        if response.status_code != expected_status_code:
            logger.warning(
                "Unexpected status for %s: expected %s, got %s, Response content, %s",
                endpoint, expected_status_code, response.status_code, response.content)
        else:
            logger.debug("Status code verified for %s: %s", endpoint, response.status_code)

        assert response.status_code == expected_status_code, f"GET Failed to return expected status code: {expected_status_code}, instead returned status code: {response.status_code}"

import os
from dotenv import load_dotenv

# This line reads the .env file and sets the variables in os.environ
load_dotenv()

BASE_URL = os.getenv("BASE_URL", "http://localhost:3050")
DEFAULT_USER_EMAIL = os.getenv("DEFAULT_USER_EMAIL", "student@example.com")
DEFAULT_USER_PASSWORD = os.getenv("DEFAULT_USER_PASSWORD", "Password123!")
DEFAULT_USER_API_KEYS = os.getenv("DEFAULT_USER_API_KEYS")
DATABASE_PATH = os.getenv("DATABASE_PATH")

#TODO: Optional: Read info from file on start
# App Status Info
APP_NAME = "SuperSQA Job Tracker"
SERVER_ENVIRONMENT = "local"
API_VERSION = "v1"

endpoints = {
    "public": {
        "get": {
            "status": "api/v1/public/status",
            "demo_stats": "api/v1/public/demo-stats",
            "rate_limit_demo": "api/v1/public/rate-limit-demo"
        }
    },
    "auth": {
        "post": {
        "register": "api/v1/auth/register",
        "login": "api/v1/auth/login",
        "change_password": "api/v1/auth/change-password"
        }
    },
    "applications":{
        "get":{
            "applications": "api/v1/applications",
            "applications_summary": "api/v1/applications/summary"
        },
        "post":{
            "applications": "api/v1/applications"
        },
        "patch": {
            "applications": "api/v1/applications"
        },
        "delete": {
            "applications": "api/v1/applications"
        }
    },
    "api_keys": {
        "get": {
            "api_keys": "api/v1/api-keys"
        },
        "post": {
            "api_keys": "api/v1/api-keys"
        },
        "delete": {
            "api_keys": "api/v1/api-keys"
        }
    }


}
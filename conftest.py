import pytest
from clients.api_client import APIClient
from clients.sql_client import SQLClient
from helpers.api_keys_helper import delete_api_keys
from helpers.applications_helper import application_all_keys, create_application, delete_application, \
    get_dummy_application_full_payload, get_dummy_application_minimal_payload


@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def unauthenticated_api_client():
    return APIClient(authenticated=False)

@pytest.fixture
def api_client_with_api_keys():
    api_client = APIClient(api_keys_auth=True)
    yield api_client
    delete_api_keys(api_client, api_client.valid_api_keys["id"])

@pytest.fixture
def unauthenticated_api_client_with_api_keys():
    unauthentic_api_client = APIClient(authenticated=False, api_keys_auth=True)
    yield unauthentic_api_client
    #cleanup -
    # In order to delete the newly created api-keys, user logs in, deletes it and loges out
    access_token = unauthentic_api_client.login()
    unauthentic_api_client.headers["Authorization"] = f"Bearer {access_token}"
    delete_api_keys(unauthentic_api_client, unauthentic_api_client.valid_api_keys["id"])
    unauthentic_api_client.headers.pop("Authorization")


# Opening a fresh sqlite3 connection for each test using a function-scoped pytest fixture.
# Because SQLite is an embedded, serverless database, opening and closing connections has almost zero overhead — especially when using an in-memory database. Giving each test its own connection guarantees complete test isolation and prevents state leaks between tests.
@pytest.fixture
def sql_client():
    return SQLClient()

@pytest.fixture
def db_all_apps(sql_client):
    return sql_client.execute_query(
        f"""
            SELECT {application_all_keys}
            FROM job_applications
        """)

@pytest.fixture
def created_application(api_client):
    app = create_application(api_client)
    yield app
    delete_application(api_client, app["id"])

@pytest.fixture
def created_full_payload_application(api_client):
    full_payload = get_dummy_application_full_payload()
    app = create_application(api_client, full_payload)
    yield app
    delete_application(api_client, app["id"])

@pytest.fixture
def created_minimal_payload_application(api_client):
    min_payload = get_dummy_application_minimal_payload()
    app = create_application(api_client, min_payload)
    yield app
    delete_application(api_client, app["id"])


# Register a command line option, for calling test case by marker @pytest.mark.tcid("[Number]"). e.g:
#   python -m pytest --tcid 1
def pytest_addoption(parser):
    parser.addoption(
        "--tcid",
        action="append",
        default=[],
        help="Run tests that match a test case id marker. Can be used multiple times."
    )

# def pytest_collection_modifyitems(config, items):
#     selected_tcids = config.getoption("--tcid")
#
#     if not selected_tcids:
#         return
#
#     selected_items = []
#     deselected_items = []
#
#     for item in items:
#         tcid_markers = item.iter_markers(name="tcid")
#         item_tcids = [marker.args[0] for marker in tcid_markers]
#
#         if any(tcid in selected_tcids for tcid in item_tcids):
#             selected_items.append(item)
#         else:
#             deselected_items.append(item)
#
#     items[:] = selected_items
#     config.hook.pytest_deselected(items=deselected_items)
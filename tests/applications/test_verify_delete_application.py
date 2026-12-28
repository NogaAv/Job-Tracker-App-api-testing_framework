import pytest

from configs.settings import endpoints
from helpers.applications_helper import create_application, application_all_keys, get_application_by_id
from helpers.error_helper import verify_error_response

endpoint = endpoints["applications"]["delete"]["applications"]

def test_verify_delete_application(api_client, sql_client):
    created_application = create_application(api_client)
    app_id = created_application["id"]

    #check against DB
    db_app_result = sql_client.execute_query(
        f"""
         SELECT {application_all_keys}
         FROM job_applications
         WHERE id='{app_id}'
         """)
    assert len(db_app_result) == 1

    api_client.delete(f"{endpoint}/{app_id}")

    # verify app deleted and fails to get returned in server response
    get_application_by_id(api_client, app_id, expected_status_code=404 )

    # verify app deleted from DB:
    db_app_result = sql_client.execute_query(
        f"""
            SELECT {application_all_keys}
            FROM job_applications
            WHERE id='{app_id}'
            """)
    assert len(db_app_result) == 0

@pytest.mark.parametrize("bad_id", [-1, 9000000000])
def test_fail_delete_application_with_invalid_id(api_client, bad_id):
    response = api_client.delete(f"{endpoint}/{bad_id}", expected_status_code=404)
    verify_error_response(response.json(), "NOT_FOUND", "Application not found")


def test_fail_delete_already_deleted_application(api_client):
    created_application = create_application(api_client)
    app_id = created_application["id"]

    api_client.delete(f"{endpoint}/{app_id}", expected_status_code=204)

    response = api_client.delete(f"{endpoint}/{app_id}", expected_status_code=404)
    verify_error_response(response.json(), "NOT_FOUND", "Application not found")

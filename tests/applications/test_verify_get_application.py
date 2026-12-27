from configs.settings import endpoints
from helpers.applications_helper import create_application, delete_application, application_all_keys, \
    convert_db_application_to_response_format
from helpers.error_helper import verify_error_response

endpoint = endpoints["applications"]["get"]["applications"]

# get app by existing id
def test_verify_get_application(api_client, sql_client, created_application):
    app_id = created_application["id"]
    response_body = api_client.get_json(f"{endpoint}/{app_id}")
    assert response_body == created_application

    # Check DB for data validity:
    db_apps = sql_client.execute_query(
        f"""
            SELECT {application_all_keys}
            FROM job_applications
            WHERE id={app_id}
        """
    )
    db_app = db_apps[0]
    convert_db_application_to_response_format(db_app)
    assert db_app == response_body

#get app non existing id
def test_fail_get_application_with_non_existing_id(api_client, sql_client, created_application):
    app_id = created_application["id"]
    non_existing_id = int(app_id) + 100
    response_body = api_client.get_json(f"{endpoint}/{non_existing_id}", expected_status_code=404)
    verify_error_response(response_body, "NOT_FOUND", "Application not found")

#create app, get app, delete app, try get it again
def test_fail_get_deleted_application(api_client, sql_client, created_application):
    created_application = create_application(api_client)
    app_id = created_application["id"]
    delete_application(api_client, app_id)
    response_body = api_client.get_json(f"{endpoint}/{app_id}", expected_status_code=404)
    verify_error_response(response_body, "NOT_FOUND", "Application not found")

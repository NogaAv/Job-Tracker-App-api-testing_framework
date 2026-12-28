import pytest

from configs.settings import endpoints
from helpers.applications_helper import create_application, apps_status_list, delete_application
from helpers.sql_helper import get_db_applications_by_user_id

endpoint = f"{endpoints["applications"]["get"]["applications_summary"]}"

expected_apps_summary_keys = {*apps_status_list, "total"}

def test_verify_get_applications_summary(api_client, sql_client):
    response_body = api_client.get_json(endpoint)

    assert response_body.keys() == expected_apps_summary_keys

    total = 0
    for k, v in response_body.items():
        assert isinstance(v, int)
        if k != "total":
            total += v

    assert total == response_body["total"]

    #Check DB for data validation
    db_apps_result = get_db_applications_by_user_id(api_client, sql_client)

    assert response_body["total"] == len(db_apps_result)

@pytest.mark.parametrize("apps_count_created", [2, 3])
def test_verify_applications_summary_updates(api_client, sql_client, apps_count_created):

    user_apps_summary = api_client.get_json(endpoint)
    apps_ids = []

    for status in apps_status_list:
        for app_count in range(apps_count_created):
            app_payload = {
                "company_name": "Acme Corp",
                "role_title": "API Test Engineer",
                "status": f"{status}"
            }

            created_app = create_application(api_client, payload=app_payload)
            apps_ids.append(created_app["id"])

            current_user_apps_summary = api_client.get_json(endpoint)
            # Expected updates to verify:
            expected_updated_status_count = user_apps_summary[status] + 1
            expected_updated_total = user_apps_summary["total"] + 1
            user_apps_summary.update({status: expected_updated_status_count })
            user_apps_summary.update({"total": expected_updated_total})
            assert current_user_apps_summary == user_apps_summary

    #cleanup
    for app_id in apps_ids:
        delete_application(api_client, app_id)






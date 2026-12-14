import pytest
from configs.settings import endpoints


@pytest.mark.tcid("002")
def test_verify_public_demo_stats(unauthenticated_api_client):
    endpoint = endpoints["public"]["get"]["demo_stats"]
    response_body = unauthenticated_api_client.get_json(endpoint)

    assert len(response_body.keys()) == 2, f"The number of keys expected is 2 but the actual number of keys is {len(response_body.keys())}"
    assert response_body["total_seeded_applications"], f"Missing required response field: 'total_seeded_applications'."
    assert isinstance(response_body["total_seeded_applications"], int), f"'total_seeded_applications' field must be int"

    assert response_body["status_counts"], f"Missing required response field: 'status_counts'."
    assert isinstance(response_body["status_counts"], dict), \
        f"The 'status_counts' type expected is Dictionary, but the actual value is: {response_body["status_counts"]}"

    total_status_count = 0
    status_options = ["potential", "applied", "in_progress", "final_stage", "hired", "rejected", "withdrawn"]
    for k, v in response_body["status_counts"].items():
        if k != "total":
            assert k in status_options, f"application status described under 'status_counts' has invalid/unrecognizable value"
            assert isinstance(v, int), f"'status_counts' for {k} field expected to be of type int, but instead has the value: {v}"
            total_status_count += v

    assert isinstance(response_body["status_counts"]["total"], int), \
        f"'status_counts[total] field expected to be of type int, but instead has the value: {response_body["status_counts"]["total"]}"
    assert response_body["status_counts"]["total"] == total_status_count






from configs.settings import endpoints
from helpers.api_keys_helper import delete_api_keys

get_endpoint = endpoints["api_keys"]["get"]["api_keys"]
post_endpoint = endpoints["api_keys"]["post"]["api_keys"]

# test deactivate key, inactivate key, rename key, delete key
#test authentication with all client auth combination options:
#       logged+no api keys, not logged+api keys, not logged+no api keys, logged+api keys
# test api keys only enables access to applications endpoint and not any other auth endpoint (which requires login)

# NOTE: by design =  api-keys auth enables sending request ONLY TO applications endpoint.
#  i.e: trying to send requests to any other endpoint, even api-keys endpoint itself returns auth error!

def test_verify_api_key_is_not_stored_as_plain_text(api_client, sql_client):

    create_api_key_payload = {
        "name": "API Testing Automation"
    }

    created_keys_json = api_client.post_json(post_endpoint, create_api_key_payload)
    full_api_key = created_keys_json["api_key"]
    api_key_id = created_keys_json["id"]
    api_key_prefix = created_keys_json["key_prefix"]

    # verify storage as retrieved in response
    stored_all_user_keys_json = api_client.get_json(get_endpoint)

    for key_json in stored_all_user_keys_json:
        assert key_json["key_prefix"].startswith("jt_live_")
        key_truncated_prefix = key_json["key_prefix"].split("_")[-1]
        assert len(key_truncated_prefix) <= 12

        if key_json["id"] == api_key_id:
            prefix_start_len = len("jt_live_")
            assert key_truncated_prefix == full_api_key[prefix_start_len: prefix_start_len + 12]

    # go to api-keys database and verify the key is not stored as plain text
    sql = f"""
            SELECT hashed_key, key_prefix
            FROM api_keys
            WHERE id = {api_key_id}
            ORDER BY id DESC;
        """

    db_api_keys = sql_client.execute_query(sql)
    assert db_api_keys[0]['key_prefix'] == api_key_prefix
    assert db_api_keys[0]['hashed_key'] != full_api_key

    #cleanup
    delete_api_keys(api_client, api_key_id)






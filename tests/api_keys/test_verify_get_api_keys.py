from collections import Counter

from helpers.api_keys_helper import api_keys_all_db_keys, convert_db_api_keys_result_to_response_format
from helpers.response_comperator_helper import is_dict_lists_equal_in_any_order
from tests.constants import API_KEYS_GET_ENDPOINT

def test_verify_authenticated_user_with_api_keys_can_get_api_keys(api_client_with_api_keys, sql_client):
    api_keys_list = api_client_with_api_keys.get_json(API_KEYS_GET_ENDPOINT)
    assert api_keys_list is not None
    assert isinstance(api_keys_list, list)

    # Validate data in DB:
    db_api_keys_list = sql_client.execute_query(
        f"""
                    SELECT {api_keys_all_db_keys}
                    FROM api_keys
                    WHERE user_id={api_client_with_api_keys.get_user_id()}
                """
    )
    assert db_api_keys_list is not None
    for db_api_key in db_api_keys_list:
        convert_db_api_keys_result_to_response_format(db_api_key)
    # Check Same items, any order
    assert is_dict_lists_equal_in_any_order(db_api_keys_list, api_keys_list)


# test getting keys when user authenticated (- logged): verify all keys indeed returned (DB) .
def test_verify_authenticated_user_can_get_api_keys(api_client, sql_client):
    api_keys_list = api_client.get_json(API_KEYS_GET_ENDPOINT)
    assert api_keys_list is not None
    assert isinstance(api_keys_list, list)
    db_api_keys = sql_client.execute_query(
        f"""
                SELECT {api_keys_all_db_keys}
                FROM api_keys
                WHERE user_id={api_client.get_user_id()}
            """
    )
    assert db_api_keys is not None
    #Check same items, same order
    assert db_api_keys == api_keys_list




def test_fail_try_get_api_keys_by_unauthentic_user_with_api_keys(unauthenticated_api_client_with_api_keys, sql_client):
    api_keys_list = unauthenticated_api_client_with_api_keys.get_json(API_KEYS_GET_ENDPOINT, expected_status_code=401)
    assert api_keys_list

def test_fail_try_get_api_keys_by_unauthentic_user_without_api_keys(unauthenticated_api_client, sql_client):
    api_keys_list = unauthenticated_api_client.get_json(API_KEYS_GET_ENDPOINT, expected_status_code=401)
    assert api_keys_list
# check- expired keys returned or get deleted from server and from db?

# test when user has not created any api-keys he gets empty list of keys


#negative:
# fail get keys when user not authenticated(logged)
# fail getting key when user not authenticated, or when user inserts api-keys to header

#def test_fail_get_keys_with_expired_time(api_client):
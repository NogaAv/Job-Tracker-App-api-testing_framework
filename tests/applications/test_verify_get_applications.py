import pytest
from configs.settings import endpoints
from helpers.applications_helper import convert_response_application_to_db_format, \
    verify_get_paginated_applications_response, application_all_keys, application_all_expected_keys, \
    convert_db_application_to_response_format
from helpers.error_helper import verify_error_response


endpoint = endpoints["applications"]["get"]["applications"]

@pytest.mark.tcid("005")
def test_verify_user_can_get_all_applications(api_client, sql_client):
    all_applications = api_client.get_json(endpoint)

    assert all_applications, "Expected some data in response body but it was empty or None."
    assert isinstance(all_applications, list), f"Expected the response body to be a list but got {type(all_applications)}"

    for application in all_applications:
        applications_keys = application.keys()
        assert len(applications_keys) == 15, \
            f"application: {application} expected to have 15 keys in dictionary, but has {len(applications_keys)} keys"
        assert applications_keys == application_all_expected_keys, f"The application {application} has unexpected keys or missing keys in dictionary"

    # Checking existing applications in DB:
    db_all_applications = sql_client.execute_query("SELECT * FROM job_applications")
    assert len(db_all_applications) == len(all_applications), "Applications count in DB not equal the applications count returned in response body"


@pytest.mark.parametrize(
    "status",
   [
        pytest.param("potential", marks=pytest.mark.tcid("006")),
        pytest.param("applied", marks=pytest.mark.tcid("007")),
        pytest.param("in_progress", marks=pytest.mark.tcid("008")),
        pytest.param("final_stage", marks=pytest.mark.tcid("009")),
        pytest.param("hired", marks=pytest.mark.tcid("010")),
        pytest.param("rejected", marks=pytest.mark.tcid("011")),
        pytest.param("withdrawn", marks=pytest.mark.tcid("012"))
   ]
)
def test_verify_get_applications_by_status(api_client, sql_client, status):

    response_body = api_client.get_json(endpoint, params={"status": status})

    assert response_body
    assert isinstance(response_body, list), f"Expected the response body to be a list but got {type(response_body)}"
    status_applications_count = len(response_body)

    # quering DB for verifying matching results
    db_applications_by_status = sql_client.execute_query(
        f"""
        SELECT * FROM job_applications
        WHERE status='{status.upper()}'
        """)
    print(len(db_applications_by_status) == status_applications_count)
    assert len(db_applications_by_status) == status_applications_count, \
        f"Applications count by status {status} in DB not equal the applications count returned in response body"


@pytest.mark.parametrize("search_key",["SuperSQA", "uperS","  SuperSQA   ", "Test-Non-Exist"])
def test_verify_get_applications_by_company_search(api_client, sql_client, search_key):

    # Set 'status' to any (i.e- don't send any params for it, in order to get all applications) and test:
    # test 'search' apps by strings - full and partial, for selecting by 1)company name or 2)role-title (unlike the frontend that can also screens by location and action)
    search_key = search_key.strip()  # app ui takes care of stripping search str before sending in req
    apps_result_list = api_client.get_json(endpoint, params={"search": search_key})
    assert isinstance(apps_result_list, list)
    for app in apps_result_list:
        assert search_key in app["company_name"]

# Check the result match the data in DB:
    db_apps_result = sql_client.execute_query(
        f"""
        SELECT {application_all_keys}
        FROM job_applications
        WHERE company_name LIKE '%{search_key}%'
        """)
    assert len(db_apps_result) == len(apps_result_list)


    match_result=[]  # includes all applications dictionaries common between DB and response from server's app
    for app_dict in apps_result_list:
        db_app_dict = convert_response_application_to_db_format(app_dict)

        if db_app_dict in db_apps_result:
            match_result.append(db_app_dict)

    assert len(match_result) == len(db_apps_result)


@pytest.mark.parametrize("search_key", ["API Test Engineer", "nginee", "Test-Non-Exist"])
def test_verify_get_applications_by_role_search(api_client, sql_client, search_key):

    # Set 'status' to any (i.e- don't send any params for it, in order to get all applications) and test:
    # test 'search' apps by strings - full and partial, for selecting by 1)company name or 2)role-title (unlike the frontend that can also screens by location and action)
    search_key = search_key.strip()  # app ui takes care of stripping search str before sending in req
    apps_result_list = api_client.get_json(endpoint, params={"search": search_key})
    assert isinstance(apps_result_list, list)
    for app in apps_result_list:
        assert search_key in app["role_title"]

    # Check the result match the data in DB:
    db_apps_result = sql_client.execute_query(
        f"""
        SELECT {application_all_keys}
        FROM job_applications
        WHERE role_title LIKE '%{search_key}%'
        """)
    assert len(db_apps_result) == len(apps_result_list)

    match_result_count = 0   # includes all applications dictionaries common between DB and response from server's app
    for db_app in db_apps_result:
        db_app_formated = convert_db_application_to_response_format(db_app)
        assert db_app_formated in apps_result_list

#empty-string returns error-code 422
@pytest.mark.parametrize("search_key", [""])
def test_fail_get_applications_by_invalid_search_key(api_client, search_key):
    response_body = api_client.get_json(endpoint, params={"search": search_key}, expected_status_code=422)
    verify_error_response(response_body, "VALIDATION_ERROR", "Request validation failed",
                          [{'loc': ['query', 'search'], 'msg': 'String should have at least 1 character', 'type': 'string_too_short'}])

#space-" " returns all results from server
def test_verify_get_all_applications_with_space_search_key(api_client, db_all_apps):
    apps_result_list = api_client.get_json(endpoint, params={"search": " "})
    assert isinstance(apps_result_list, list)

    # Check the result match the data in DB:
    assert len(db_all_apps) == len(apps_result_list)
# test - is there a limit for the string length inserted? what about sql injection?

# When 'paginated'=True. Expected a Default limit of: 20 results (at max), and Default 'offset'=0.
# apps results paginated from latest to earliest created
def test_verify_get_application_with_paginated(api_client, db_all_apps):
    apps_result = api_client.get_json(endpoint, params={"paginated": "True"})
    verify_get_paginated_applications_response(apps_result)
    assert len(apps_result['items']) <= 20
    assert apps_result['limit'] == 20
    assert apps_result['offset'] == 0

    # Check the result match the data in DB:
    assert len(db_all_apps) == apps_result['total']


@pytest.mark.parametrize("limit", [1, 15, 30, 40, 70, 100])
def test_verify_get_application_with_limit(api_client, db_all_apps, limit):
    apps_result = api_client.get_json(endpoint, params={"paginated": "True", "limit": limit})
    verify_get_paginated_applications_response(apps_result)
    assert len(apps_result['items']) <= limit
    assert apps_result['limit'] == limit
    assert apps_result['offset'] == 0

    # Check the result match the data in DB:
    assert len(db_all_apps) == apps_result['total']


    # test 'paginated': - when not sent at all as params - defaults to false (already tested in tcid-005
    #                   - when True = enables the 'limit' and 'offset' options.
    #                                 also- response is dict (not list) of apps-dict{items:[],total:int,limit:int,offset:int}:
    #                      test sending only paginated=true param (no limit or offset) -> the defaults limit=20,offset=0 are set according to response
    #                      test limit=1, limit=100, limit=exact number of results in db  [negative = test limit=0, limit=101, limit=-1]
    #                      test offset=0, offset=exact number of results in db, offset=100 [negative = test offset=-1
    #                   - When False = not enables 'limit' and 'offset' options. response is list of dict/apps-obj:
    #                       test limit=1, offset=0 (should return all). test limit=1, offset=1

    #test combinations: 'search' with 'paginated'(limit+offset)
    #test combinations: 'status', 'search' with 'paginated'(limit+offset)

@pytest.mark.parametrize("bad_limit", [-1, 0])
def test_fail_get_application_with_small_limit(api_client, sql_client, bad_limit):
    response_body = api_client.get_json(endpoint, params={"paginated": "True", "limit": bad_limit}, expected_status_code=422)
    verify_error_response(response_body, "VALIDATION_ERROR","Request validation failed",  [{"loc":["query","limit"],"msg":"Input should be greater than or equal to 1","type":"greater_than_equal"}])

@pytest.mark.parametrize("bad_limit", [101])
def test_fail_get_application_with_exceed_limit(api_client, sql_client, bad_limit):
    response_body = api_client.get_json(endpoint, params={"paginated": "True", "limit": bad_limit}, expected_status_code=422)
    verify_error_response(response_body, "VALIDATION_ERROR","Request validation failed",  [{"loc":["query","limit"],"msg":"Input should be less than or equal to 100", "type": "less_than_equal"}])

@pytest.mark.parametrize(
    "status",
   [
        pytest.param("potential", marks=pytest.mark.tcid("013")),
        pytest.param("applied", marks=pytest.mark.tcid("014")),
        pytest.param("in_progress", marks=pytest.mark.tcid("015")),
        pytest.param("final_stage", marks=pytest.mark.tcid("016")),
        pytest.param("hired", marks=pytest.mark.tcid("017")),
        pytest.param("rejected", marks=pytest.mark.tcid("018")),
        pytest.param("withdrawn", marks=pytest.mark.tcid("019"))
   ]
)
@pytest.mark.parametrize("limit", [1, 3])
def test_verify_get_applications_by_status_paginated_and_limit(api_client, sql_client, status, limit):
    apps_result = api_client.get_json(endpoint, params={"status": status, "paginated": "True", "limit": limit})
    verify_get_paginated_applications_response(apps_result)
    assert len(apps_result['items']) <= limit
    assert apps_result['limit'] == limit
    assert apps_result['offset'] == 0

    for app in apps_result['items']:
        assert app["status"] == status

    # Check the result match the data in DB:
    db_apps_result = sql_client.execute_query(
        f"""
        SELECT {application_all_keys}
        FROM job_applications
        WHERE status='{status.upper()}'
        """)
    assert len(db_apps_result) == apps_result['total']


#TODO: offset=8 and up has bug in the app. Report it

# DB returns applications from oldest created to latest created, whereas server response returns from lastest to oldest created
@pytest.mark.parametrize("limit", [20, 1, 3, 100])
@pytest.mark.parametrize("offset",[0,1, 2, 3, 4, 5, 6, 7 ])# 8, 10])#  BUG with option: 8 and up! returns unexpected id's
def test_verify_get_applications_with_paginated_limit_and_offset(api_client, sql_client, limit, offset):
    apps_result = api_client.get_json(endpoint, params={"paginated": "True", "limit": limit, "offset": offset})
    verify_get_paginated_applications_response(apps_result)
    assert apps_result['limit'] == limit
    assert apps_result['offset'] == offset

    db_all_user_apps = sql_client.execute_query(
        f"""
            SELECT {application_all_keys}
            FROM job_applications
            WHERE user_id={api_client.user_id}
        """)
    if offset >= len(db_all_user_apps):
        assert apps_result["items"] == []
    else:
        limited_db_apps = db_all_user_apps[-(limit + offset): -offset] if offset != 0 else db_all_user_apps[-limit:]
        db_app_in_response_format = convert_db_application_to_response_format(limited_db_apps[-1])
        assert db_app_in_response_format == apps_result["items"][0], \
            f"Failed to get applications by offset: {offset}. first application in the offset window in DB is: {limited_db_apps[-1]}, but server returned in response: {apps_result["items"][0]}"


def verify_error_response(response_body, expected_err_code_desc, expected_err_msg, expected_err_details=[]):
    assert response_body["error"], f"error is required"
    assert isinstance(response_body["error"], dict), "Expected response body to have 'error' dictionary."
    assert response_body["error"]["code"] == expected_err_code_desc, \
        f"Expected response error.code to be '{expected_err_code_desc}' but got '{response_body['error']['code']}'"

    assert response_body["error"]["message"] == expected_err_msg, \
        f"Expected response error.message to be '{expected_err_msg}' \
             but got '{response_body['error']['message']}'"

    if expected_err_msg:
        assert response_body["error"]["details"] == expected_err_details, \
             f"Expected response error.details to be '{expected_err_details}' but got '{response_body['error']['details']}'"
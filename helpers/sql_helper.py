from helpers.applications_helper import application_all_keys


def get_db_applications_by_user_id(api_client, sql_client):
    return sql_client.execute_query(
              f"""
              SELECT {application_all_keys}
              FROM job_applications
              WHERE user_id={api_client.user_id}
              """)
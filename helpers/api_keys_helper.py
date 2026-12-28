from configs.settings import endpoints

expected_api_keys_response_fields = {"id", "name", "key_prefix", "is_active","last_used_at",
                                     "expires_at", "created_at", "updated_at", "api_key"}

delete_endpoint = endpoints["api_keys"]["delete"]["api_keys"]

def delete_api_keys(api_client, api_key_id):
    api_client.delete(f"{delete_endpoint}/{api_key_id}")

from configs.settings import endpoints

post_endpoint = endpoints["api_keys"]["post"]["api_keys"]

#positive
# can create api keys when logged - with expires_at, without expires_at(null)

#test name as empty string. and when over 100 characters (limit is 1-100 chars)
#test invalid timestamp string in 'expires_at', like text, past time. test sending iso, and datetime

#negative
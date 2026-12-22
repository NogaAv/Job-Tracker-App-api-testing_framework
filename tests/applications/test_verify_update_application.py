from configs.settings import endpoints


endpoint = endpoints["applications"]["get"]["applications"]

#test regular partial payload - updating with new data already valued keys
#test regular partial payload - updating with null already valued keys

#test regular partial payload - updating non valued keys(with null in db) - with new data

#test regular full payload

# test empty payload

#test payload with non-existing/invalid keys
#test update non-datetime format (iso) sent

#update non-existing id app/missing id in req
#send 2 requests one after the other - validate the latest is the final update
#update non-existing enums(remote type, status)
#try update extra fields in db (id, created at updated at)
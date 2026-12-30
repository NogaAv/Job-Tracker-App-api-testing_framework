
# testing using the keys in multiple scenarios of expiration_at :

# test using when expiration is in valid timeframe
# test using keys when expiration passed
# test what happens in db when keys expired - is key still exists or deleted? -> Answer: They are kept and not deleted. keeping expired API keys in the database is not a bug—it is standard practice. Most production systems retain expired credentials rather than immediately deleting them.

#test using when expiration is null


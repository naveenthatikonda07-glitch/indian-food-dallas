def get_user_data(user_id):
    # Hardcoded secret
    api_key = "1234567890123456789012345"
    
    # SQL Injection
    query = "SELECT * FROM users WHERE id = " + str(user_id)
    
    return query, api_key
   
   
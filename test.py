from app.core.security import create_access_token

data = {"sub":"1"}

print(create_access_token(data))

# JWT Handler
def encode_token(payload: dict) -> str:
    import jwt
    return jwt.encode(payload, "secret", algorithm="HS256")

def decode_token(token: str) -> dict:
    import jwt
    return jwt.decode(token, "secret", algorithms=["HS256"])

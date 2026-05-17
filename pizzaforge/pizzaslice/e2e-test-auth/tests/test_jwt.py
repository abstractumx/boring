
# JWT Tests
def test_encode_decode():
    from src.auth.jwt_handler import encode_token, decode_token
    token = encode_token({"user_id": "123"})
    payload = decode_token(token)
    assert payload["user_id"] == "123"

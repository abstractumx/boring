
# Token Manager
class TokenManager:
    def __init__(self):
        self.tokens = {}
    
    def create_refresh_token(self, user_id: str) -> str:
        token = f"refresh_{user_id}_{time.time()}"
        self.tokens[token] = user_id
        return token

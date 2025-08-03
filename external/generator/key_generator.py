import uuid
import secrets
def get_keys():
    keys = {}
    keys["api_key"] = str(uuid.uuid4())
    keys["secret_key"] = secrets.token_hex(32)

    return keys
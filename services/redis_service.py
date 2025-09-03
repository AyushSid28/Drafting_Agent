import os
import redis
import json

class RedisService:
    def __init__(self, host=None, port=None, db=None):
        self.host = host or os.getenv('REDIS_HOST', 'localhost')
        self.port = int(port or os.getenv('REDIS_PORT', 6379))
        self.db = int(db or os.getenv('REDIS_DB', 0))
        self.client = redis.Redis(host=self.host, port=self.port, db=self.db, decode_responses=True)

    def store_document(self, session_id: str, document_data: dict):
        key = f"session:{session_id}:document"
        self.client.set(key, json.dumps(document_data))

    def get_document(self, session_id: str) -> dict:
        key = f"session:{session_id}:document"
        data = self.client.get(key)
        if data:
            return json.loads(data)
        return None

    def delete_document(self, session_id: str):
        key = f"session:{session_id}:document"
        self.client.delete(key) 
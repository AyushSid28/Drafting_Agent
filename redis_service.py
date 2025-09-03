import os
import redis
import json
from typing import Any, Dict, Optional

# Optional: Load from .env if you're using it
from dotenv import load_dotenv
load_dotenv()

SESSION_TIMEOUT = 2 * 60 * 60  # 2 hours


class RedisService:
    def __init__(self):
        # Fallbacks
        self.host = os.getenv("REDIS_HOST", "localhost")
        self.port = int(os.getenv("REDIS_PORT", 6379))
        self.db = int(os.getenv("REDIS_DB", 0))
        self.password = os.getenv("REDIS_PASSWORD", None)
        self._client = None  # Lazy initialization

        print(f"🔗 Redis Config: {self.host}:{self.port} (DB: {self.db})")
        print(f"🔑 Password set: {'Yes' if self.password else 'No'}")

    def get_client(self):
        if not self._client:
            self._client = redis.Redis(
                host=self.host,
                port=self.port,
                db=self.db,
                password=self.password,
                decode_responses=True,
            )
        return self._client

    def test_connection(self):
        try:
            self.get_client().ping()
            print("✅ Redis connection successful.")
        except redis.AuthenticationError:
            print("❌ Authentication failed: Invalid Redis password.")
        except redis.ConnectionError as e:
            print(f"❌ Connection error: {e}")
        except Exception as e:
            print(f"❌ Unexpected Redis error: {e}")

    def _make_key(self, namespace: str, key: str) -> str:
        return f"{namespace}:{key}"

    def _set_data(self, namespace: str, key: str, data: Dict[str, Any], expire: bool = True):
        client = self.get_client()
        redis_key = self._make_key(namespace, key)
        client.set(redis_key, json.dumps(data))
        if expire:
            client.expire(redis_key, SESSION_TIMEOUT)

    def _get_data(self, namespace: str, key: str) -> Optional[Dict[str, Any]]:
        client = self.get_client()
        redis_key = self._make_key(namespace, key)
        data = client.get(redis_key)
        return json.loads(data) if data else None

    def _delete_data(self, namespace: str, key: str):
        self.get_client().delete(self._make_key(namespace, key))

    def _get_ttl(self, namespace: str, key: str):
        return self.get_client().ttl(self._make_key(namespace, key))

    def _exists(self, namespace: str, key: str) -> bool:
        return self.get_client().exists(self._make_key(namespace, key)) > 0

    # SPA session APIs
    def set_spa_session(self, key: str, data: Dict[str, Any]):
        self._set_data("spa_generation_sessions", key, data)

    def get_spa_session(self, key: str) -> Optional[Dict[str, Any]]:
        return self._get_data("spa_generation_sessions", key)

    def delete_spa_session(self, key: str):
        self._delete_data("spa_generation_sessions", key)

    def spa_session_exists(self, key: str) -> bool:
        return self._exists("spa_generation_sessions", key)

    def get_spa_session_ttl(self, key: str):
        return self._get_ttl("spa_generation_sessions", key)

    def extend_spa_session(self, key: str, timeout_seconds: Optional[int] = None):
        self.get_client().expire(
            self._make_key("spa_generation_sessions", key),
            timeout_seconds or SESSION_TIMEOUT,
        )

    # Sync flow session APIs
    def set_sync_flow_session(self, key: str, data: Dict[str, Any]):
        self._set_data("sync_flow_sessions", key, data)

    def get_sync_flow_session(self, key: str) -> Optional[Dict[str, Any]]:
        return self._get_data("sync_flow_sessions", key)

    def delete_sync_flow_session(self, key: str):
        self._delete_data("sync_flow_sessions", key)

    def sync_flow_session_exists(self, key: str) -> bool:
        return self._exists("sync_flow_sessions", key)

    def get_sync_flow_session_ttl(self, key: str):
        return self._get_ttl("sync_flow_sessions", key)

    def extend_sync_flow_session(self, key: str, timeout_seconds: Optional[int] = None):
        self.get_client().expire(
            self._make_key("sync_flow_sessions", key),
            timeout_seconds or SESSION_TIMEOUT,
        )

    # Add similar methods for uploaded_documents, etc. as needed

    # Uploaded documents APIs
    def set_uploaded_document(self, key: str, data: Dict[str, Any]):
        self._set_data("uploaded_documents", key, data)

    def get_uploaded_document(self, key: str) -> Optional[Dict[str, Any]]:
        return self._get_data("uploaded_documents", key)

    def delete_uploaded_document(self, key: str):
        self._delete_data("uploaded_documents", key)

    def uploaded_document_exists(self, key: str) -> bool:
        return self._exists("uploaded_documents", key)

    def get_uploaded_document_ttl(self, key: str):
        return self._get_ttl("uploaded_documents", key)

    def extend_uploaded_document(self, key: str, timeout_seconds: Optional[int] = None):
        self.get_client().expire(
            self._make_key("uploaded_documents", key),
            timeout_seconds or SESSION_TIMEOUT,
        )


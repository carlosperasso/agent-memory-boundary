import unittest
from datetime import datetime, timezone
from agent_memory_boundary.core import MemoryStore, StorageDecision, classify_memory


class MemoryTests(unittest.TestCase):
    def test_sensitive_data_is_blocked(self):
        result = classify_memory("My password is secret123")
        self.assertEqual(result.decision, StorageDecision.DO_NOT_STORE)

    def test_preference_requires_confirmation(self):
        result = classify_memory("I prefer written reports")
        self.assertEqual(result.decision, StorageDecision.PERSIST_CONFIRMATION_REQUIRED)

    def test_store_and_forget(self):
        now = datetime(2026, 1, 1, tzinfo=timezone.utc)
        decision = classify_memory("I prefer written reports", explicit_persist=True, now=now)
        store = MemoryStore()
        store.add("user-1", "I prefer written reports", decision, now)
        self.assertEqual(len(store.active("user-1", now)), 1)
        self.assertEqual(store.forget("user-1"), 1)


if __name__ == "__main__":
    unittest.main()

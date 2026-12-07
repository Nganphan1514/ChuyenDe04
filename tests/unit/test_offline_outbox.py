"""Automated Unit Tests for SQLite OfflineOutbox (idempotency, retry, DEAD_LETTER)."""
import unittest

from edge_core.sync.offline_outbox import OfflineOutbox


class TestOfflineOutbox(unittest.TestCase):
    def setUp(self):
        self.outbox = OfflineOutbox(db_path=":memory:", max_retries=3)

    def tearDown(self):
        self.outbox.close()

    def test_enqueue_and_idempotent_duplicate_event_id(self):
        eid1 = self.outbox.enqueue({"alert_type": "DROWSY"}, event_id="evt-uuid-001")
        eid2 = self.outbox.enqueue({"alert_type": "DROWSY"}, event_id="evt-uuid-001")
        self.assertEqual(eid1, eid2)
        self.assertEqual(self.outbox.count_by_status("PENDING"), 1)

    def test_mark_sent_removes_from_pending(self):
        eid = self.outbox.enqueue({"alert_type": "FATIGUED"}, event_id="evt-uuid-002")
        self.assertEqual(self.outbox.count_by_status("PENDING"), 1)
        self.outbox.mark_sent(eid)
        self.assertEqual(self.outbox.count_by_status("PENDING"), 0)
        self.assertEqual(self.outbox.count_by_status("SENT"), 1)

    def test_retry_then_dead_letter_after_max_retries(self):
        eid = self.outbox.enqueue({"alert_type": "DROWSY"}, event_id="evt-uuid-003")
        self.assertEqual(self.outbox.mark_failed(eid, "Timeout 1"), "PENDING")
        self.assertEqual(self.outbox.mark_failed(eid, "Timeout 2"), "PENDING")
        self.assertEqual(self.outbox.mark_failed(eid, "Timeout 3"), "DEAD_LETTER")
        self.assertEqual(self.outbox.count_by_status("PENDING"), 0)
        self.assertEqual(self.outbox.count_by_status("DEAD_LETTER"), 1)


if __name__ == "__main__":
    unittest.main()

import unittest
from datetime import datetime, timedelta

import tasks

T0 = datetime(2026, 11, 30, 9, 0, 0)


def m(n):
    return T0 + timedelta(minutes=n)


class TestTasks(unittest.TestCase):
    def test_add_task_valid(self):
        d = tasks.add_task({}, "Belajar DDP 1", "high", m(0))
        result = tasks.get_tasks(d)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["title"], "Belajar DDP 1")
        self.assertEqual(result[0]["priority"], "high")
        self.assertFalse(result[0]["completed"])

    def test_add_task_empty_title_ignored(self):
        d = tasks.add_task({}, "   ", "high", m(0))
        self.assertEqual(tasks.get_tasks(d), [])

    def test_invalid_priority_defaults_to_medium(self):
        d = tasks.add_task({}, "Kerjakan TP", "urgent", m(0))
        self.assertEqual(tasks.get_tasks(d)[0]["priority"], "medium")

    def test_sorting_by_priority_and_completion(self):
        d = {}
        d = tasks.add_task(d, "Tugas Low", "low", m(0))
        d = tasks.add_task(d, "Tugas High", "high", m(1))
        d = tasks.add_task(d, "Tugas Medium", "medium", m(2))

        ordered = tasks.get_tasks(d)
        self.assertEqual(
            [t["title"] for t in ordered],
            ["Tugas High", "Tugas Medium", "Tugas Low"],
        )

        # Selesaikan Tugas High -> harus turun ke paling bawah
        high_id = ordered[0]["id"]
        d = tasks.toggle_task(d, high_id, m(5))
        ordered_after = tasks.get_tasks(d)
        self.assertEqual(
            [t["title"] for t in ordered_after],
            ["Tugas Medium", "Tugas Low", "Tugas High"],
        )
        self.assertTrue(ordered_after[-1]["completed"])
        self.assertIsNotNone(ordered_after[-1]["completed_at"])

    def test_get_tasks_exclude_completed(self):
        d = tasks.add_task({}, "Tugas A", "high", m(0))
        task_id = tasks.get_tasks(d)[0]["id"]
        d = tasks.toggle_task(d, task_id, m(1))
        self.assertEqual(tasks.get_tasks(d, include_completed=False), [])

    def test_update_task_priority(self):
        d = {}
        d = tasks.add_task(d, "Tugas 1", "low", m(0))
        d = tasks.add_task(d, "Tugas 2", "medium", m(1))
        t1_id = d["tasks"][0]["id"]

        d = tasks.update_task_priority(d, t1_id, "HIGH")
        self.assertEqual(tasks.get_tasks(d)[0]["title"], "Tugas 1")

    def test_delete_task(self):
        d = tasks.add_task({}, "Hapus aku", "low", m(0))
        task_id = tasks.get_tasks(d)[0]["id"]
        d = tasks.delete_task(d, task_id)
        self.assertEqual(tasks.get_tasks(d), [])

    def test_delete_missing_id_does_not_crash(self):
        d = tasks.delete_task({}, "id-tidak-ada")
        self.assertEqual(tasks.get_tasks(d), [])


if __name__ == "__main__":
    unittest.main()
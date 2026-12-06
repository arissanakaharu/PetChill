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
        self.assertEqual(result[0]["course"], "Lainnya")
        self.assertIsNone(result[0]["deadline"])
        self.assertFalse(result[0]["completed"])

    def test_add_task_with_course_and_deadline(self):
        d = tasks.add_task(
            {},
            "Latihan rekursi",
            "high",
            m(0),
            course="DDP",
            deadline="2026-12-02",
        )
        t = tasks.get_tasks(d)[0]
        self.assertEqual(t["course"], "DDP")
        self.assertEqual(t["deadline"], "2026-12-02")

        d2 = tasks.add_task({}, "Tugas Matdis", "medium", m(0), course="Matdis", deadline=m(60))
        self.assertEqual(tasks.get_tasks(d2)[0]["deadline"], m(60).isoformat())

    def test_invalid_course_and_deadline_fallback(self):
        d = tasks.add_task(
            {},
            "Tugas random",
            "medium",
            m(0),
            course="Fisika",
            deadline="bukan-tanggal",
        )
        t = tasks.get_tasks(d)[0]
        self.assertEqual(t["course"], "Lainnya")
        self.assertIsNone(t["deadline"])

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

        high_id = ordered[0]["id"]
        d = tasks.toggle_task(d, high_id, m(5))
        ordered_after = tasks.get_tasks(d)
        self.assertEqual(
            [t["title"] for t in ordered_after],
            ["Tugas Medium", "Tugas Low", "Tugas High"],
        )
        self.assertTrue(ordered_after[-1]["completed"])
        self.assertIsNotNone(ordered_after[-1]["completed_at"])

    def test_get_tasks_filter_completed(self):
        d = {}
        d = tasks.add_task(d, "Belum selesai", "high", m(0))
        d = tasks.add_task(d, "Sudah selesai", "low", m(1))
        done_id = d["tasks"][1]["id"]
        d = tasks.toggle_task(d, done_id, m(2))

        self.assertEqual(len(tasks.get_tasks(d, completed=None)), 2)
        self.assertEqual(
            [t["title"] for t in tasks.get_tasks(d, completed=False)],
            ["Belum selesai"],
        )
        self.assertEqual(
            [t["title"] for t in tasks.get_tasks(d, completed=True)],
            ["Sudah selesai"],
        )

    def test_find_task(self):
        d = tasks.add_task({}, "Cari aku", "high", m(0))
        task_id = tasks.get_tasks(d)[0]["id"]
        self.assertEqual(tasks.find_task(d, task_id)["title"], "Cari aku")
        self.assertIsNone(tasks.find_task(d, "tidak-ada"))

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
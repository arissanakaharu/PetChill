import uuid
from datetime import datetime

PRIORITY_ORDER = {"high": 0, "medium": 1, "low": 2}
DEFAULT_PRIORITY = "medium"

COURSES = ["DDP", "Matdis", "Kalkulus", "PSD", "Lainnya"]
DEFAULT_COURSE = "Lainnya"

# Menormalkan input prioritas ke high/medium/low. Tidak valid -> medium
def _normalize_priority(priority):
    if isinstance(priority, str):
        cleaned = priority.strip().lower()
        if cleaned in PRIORITY_ORDER:
            return cleaned
    return DEFAULT_PRIORITY

# Menormalkan mata kuliah sesuai daftar COURSES. Tidak valid -> Lainnya
def _normalize_course(course):
    if isinstance(course, str) and course.strip() in COURSES:
        return course.strip()
    return DEFAULT_COURSE

# Menerima date/datetime atau string ISO. Hasil: string ISO atau None
def _normalize_deadline(deadline):
    if deadline is None:
        return None
    if hasattr(deadline, "isoformat"):
        return deadline.isoformat()
    if isinstance(deadline, str):
        cleaned = deadline.strip()
        try:
            datetime.fromisoformat(cleaned)
            return cleaned
        except ValueError:
            return None
    return None

# Mengambil list tasks dari data, buat list kosong jika belum ada/rusak
def _tasks(data):
    tasks = data.get("tasks")
    if not isinstance(tasks, list):
        tasks = []
        data["tasks"] = tasks
    return tasks

# Mengembalikan dict tugas berdasarkan ID, atau None jika tidak ada
def find_task(data, task_id):
    for task in _tasks(data):
        if isinstance(task, dict) and task.get("id") == task_id:
            return task
    return None


def add_task(
    data,
    title,
    priority=DEFAULT_PRIORITY,
    now=None,
    course=DEFAULT_COURSE,
    deadline=None,
):
# Menambah tugas baru. Judul kosong/spasi aja diabaikan
    if not isinstance(title, str) or not title.strip():
        return data

    tasks = _tasks(data)
    timestamp = (now or datetime.now()).isoformat()
    tasks.append(
        {
            "id": str(uuid.uuid4()),
            "title": title.strip(),
            "course": _normalize_course(course),
            "priority": _normalize_priority(priority),
            "deadline": _normalize_deadline(deadline),
            "completed": False,
            "created_at": timestamp,
            "completed_at": None,
        }
    )
    return data

# Mengubah status selesai <-> belum selesai pada tugas berdasarkan ID
def toggle_task(data, task_id, now=None):
    task = find_task(data, task_id)
    if task is not None:
        is_done = not bool(task.get("completed", False))
        task["completed"] = is_done
        task["completed_at"] = (now or datetime.now()).isoformat() if is_done else None
    return data

# Mengubah prioritas tugas berdasarkan ID
def update_task_priority(data, task_id, priority):
    task = find_task(data, task_id)
    if task is not None:
        task["priority"] = _normalize_priority(priority)
    return data

# Menghapus tugas berdasarkan ID. Jika tidak ditemukan, tidak error
def delete_task(data, task_id):
    tasks = _tasks(data)
    for task in tasks:
        if isinstance(task, dict) and task.get("id") == task_id:
            tasks.remove(task)
            break
    return data

# Kunci pengurutan: belum selesai dulu, baru high > medium > low, baru terlama
def _sort_key(task):
    completed = bool(task.get("completed", False))
    priority_rank = PRIORITY_ORDER[_normalize_priority(task.get("priority"))]
    created_at = str(task.get("created_at") or "")
    return (completed, priority_rank, created_at)

# Mengambil list tugas terurut. completed: None (semua), False (belum), True (selesai)
def get_tasks(data, completed=None):
    raw = data.get("tasks", [])
    if not isinstance(raw, list):
        return []
    items = [task for task in raw if isinstance(task, dict)]
    if completed is not None:
        items = [task for task in items if bool(task.get("completed", False)) == completed]
    return sorted(items, key=_sort_key)
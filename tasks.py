import uuid
from datetime import datetime

PRIORITY_ORDER = {"high": 0, "medium": 1, "low": 2}
DEFAULT_PRIORITY = "medium"

# Menormalkan input prioritas ke high/medium/low. Tidak valid bakal jadi medium (basically nilai default)
def _normalize_priority(priority):
    
    if isinstance(priority, str):
        cleaned = priority.strip().lower()
        if cleaned in PRIORITY_ORDER:
            return cleaned
    return DEFAULT_PRIORITY

# Mengambil list tasks dari data, buat list kosong jika belum ada/rusak.
def _tasks(data):
    
    tasks = data.get("tasks")
    if not isinstance(tasks, list):
        tasks = []
        data["tasks"] = tasks
    return tasks

# Menambah tugas baru. Judul kosong/spasi aja dibiarin
def add_task(data, title, priority=DEFAULT_PRIORITY, now=None):
    
    if not isinstance(title, str) or not title.strip():
        return data

    tasks = _tasks(data)
    timestamp = (now or datetime.now()).isoformat()
    tasks.append(
        {
            "id": str(uuid.uuid4()),
            "title": title.strip(),
            "priority": _normalize_priority(priority),
            "completed": False,
            "created_at": timestamp,
            "completed_at": None,
        }
    )
    return data

# Mengubah status selesai <-> belum selesai pada tugas berdasarkan ID
def toggle_task(data, task_id, now=None):
    
    for task in _tasks(data):
        if isinstance(task, dict) and task.get("id") == task_id:
            is_done = not bool(task.get("completed", False))
            task["completed"] = is_done
            task["completed_at"] = (now or datetime.now()).isoformat() if is_done else None
            break
    return data

# Mengubah prioritas tugas berdasarkan ID
def update_task_priority(data, task_id, priority):

    for task in _tasks(data):
        if isinstance(task, dict) and task.get("id") == task_id:
            task["priority"] = _normalize_priority(priority)
            break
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

# Mengembalikan salinan list tugas yang sudah diurutkan berdasarkan prioritas
def get_tasks(data, include_completed=True):
    
    raw = data.get("tasks", [])
    if not isinstance(raw, list):
        return []
    items = [task for task in raw if isinstance(task, dict)]
    if not include_completed:
        items = [task for task in items if not task.get("completed", False)]
    return sorted(items, key=_sort_key)
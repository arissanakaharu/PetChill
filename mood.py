from datetime import datetime

VALID_MOODS = ("happy", "okay", "tired", "stressed")

MOOD_LABELS = {
    "happy": "Happy",
    "okay": "Okay",
    "tired": "Tired",
    "stressed": "Stressed",
}

DEFAULT_GREETING = "Pelan-pelan aja. Istirahat juga bagian dari rencana!"

MOOD_GREETINGS = {
    "happy": "Senang deh lihat kamu bersemangat hari ini. Tetap selipkan jeda di sela belajar ya!",
    "okay": "Halo! Pelan-pelan aja hari ini, yang penting tetap aman dan nyaman :)",
    "tired": "Lagi capek ya? Gapapa kalau hari ini jalannya lebih pelan, istirahat dulu kalau kamu butuh!",
    "stressed": "Tarik napas dulu! It's okay, kita coba selesain one by one, gak perlu semua sekaligus!",
}

DEFAULT_MOOD = {"current": None, "updated_at": None}

# Mengambil bagian mood dari data; perbaiki otomatis jika belum ada/rusak
def _mood(data):
    mood = data.get("mood")
    if not isinstance(mood, dict):
        mood = dict(DEFAULT_MOOD)
        data["mood"] = mood
    for key, value in DEFAULT_MOOD.items():
        mood.setdefault(key, value)
    return mood

# Menormalkan string mood ke huruf kecil jika valid, selain itu None
def _normalize_mood(mood):
    if isinstance(mood, str):
        cleaned = mood.strip().lower()
        if cleaned in VALID_MOODS:
            return cleaned
    return None

# Mengosongkan mood saat ini (mood check-in bersifat opsional)
def clear_mood(data):
    state = _mood(data)
    state["current"] = None
    state["updated_at"] = None
    return data

# Menyimpan mood pilihan pengguna. Mood tak valid diabaikan tanpa error
def set_mood(data, mood, now=None):
    if mood is None or (isinstance(mood, str) and not mood.strip()):
        return clear_mood(data)

    normalized = _normalize_mood(mood)
    if normalized is None:
        return data

    state = _mood(data)
    state["current"] = normalized
    state["updated_at"] = (now or datetime.now()).isoformat()
    return data

# Mengembalikan mood saat ini (happy/okay/tired/stressed) atau None
def get_mood(data):
    raw = data.get("mood")
    if not isinstance(raw, dict):
        return None
    return _normalize_mood(raw.get("current"))

# Mengembalikan teks sapaan untuk label mood tertentu, atau sapaan default
def get_greeting_for_mood(mood):
    normalized = _normalize_mood(mood)
    if normalized is None:
        return DEFAULT_GREETING
    return MOOD_GREETINGS.get(normalized, DEFAULT_GREETING)

# Mengembalikan teks sapaan berdasarkan mood di data, atau sapaan default
def get_greeting(data):
    return get_greeting_for_mood(get_mood(data))
import focus # mengimpor modul focus

REST_SUGGESTIONS = [ # saran istirahat
    "Minum air putih",
    "Istirahatkan mata",
    "Lakukan peregangan",
    "Ambil jeda singkat"
]

def should_show_reminder(data, now, ui_state=None): 
    if isinstance(ui_state, dict) and ui_state.get("reminder_dismissed", False):
        return False # jika banner sudah ditutup sementara, jangan tampilkan banner

    return focus.is_rest_required(data, now) # mengecek apakah pengguna membutuhkan istirahat

def dismiss_reminder(ui_state): # membuat dictionary jika ui_state belum tersedia
    if not isinstance(ui_state, dict):
        ui_state = {}

    ui_state["reminder_dismissed"] = True # menandai banner sudah ditutup sementara
    return ui_state

def confirm_break(data, now, ui_state=None):
    if isinstance(ui_state, dict): # menghapus status dismiss setelah pengguna mengonfirmasi istirahat
        ui_state["reminder_dismissed"] = False

    return focus.record_break(data, now) # mencatat istirahat dan mereset akumulasi fokus

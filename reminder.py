import focus # mengimpor modul focus

REST_SUGGESTIONS = [ # saran istirahat
    "Minum air putih",
    "Istirahatkan mata",
    "Lakukan peregangan",
    "Ambil jeda singkat"
]

def should_show_reminder(data, now): # mengecek apakah pengguna sudah membutuhkan istirahat
    return focus.is_rest_required(data, now) # mengembalikan hasil True atau False

def confirm_break(data, now): # mencatat bahwa pengguna sudah selesai beristirahat
    return focus.record_break(data, now)
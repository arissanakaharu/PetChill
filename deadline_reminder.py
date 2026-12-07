from datetime import date, datetime, time # mengimpor datetime untuk membandingkan tanggal

def get_deadline_reminders(data, now): # mendefinisikan fungsi untuk reminder deadline
    if not isinstance(data, dict): # jika data tidak bertipe dictionary, akan mengembalikan None
        return None 

    tasks = data.get("tasks", []) # mengambil data tugas, kalau tidak ada disimpan list kosong

    if not isinstance(tasks, list): # jika tasks tidak bertipe list, akan mengembalikan None
        return None 

    reminders = [] # membuat list kosong untuk menampung semua reminder

    for task in tasks:
        if not isinstance(task, dict) or task.get("completed", False): # jika tugas sudah selesai, tidak akan diberi reminder
            continue

        deadline = task.get("deadline") # menyimpan deadline sebuah tugas ke variabel deadline

        if not isinstance(deadline, str) or not deadline.strip():
            continue # kalau deadline tidak bertipe string atau deadline kosong, tidak akan diberi reminder

        deadline = deadline.strip() # menghapus spasi di awal dan akhir string deadline

        try:
            if len(deadline) == 10: # jika panjang deadline = 10, anggap user hanya memasukkan tanggal
                deadline = datetime.combine(
                    date.fromisoformat(deadline),
                    time(23, 59) # menggabungkan tanggal hasil input user dan jam 23:59
                )
            elif len(deadline) > 10: # jika panjang deadline > 10, coba proses sebagai format tanggal dan waktu
                deadline = datetime.fromisoformat(deadline)
            else: # jika panjang deadline < 10, tidak akan diberi reminder
                continue

        except ValueError: # jika tanggal tidak valid, tidak akan diberi reminder
            continue

        days_until = (deadline.date() - now.date()).days # mengambil selisih hari deadline dan hari ini

        if days_until > 3: # jika deadline masih lebih dari 3 hari, tidak akan ditampilkan reminder
            continue

        if deadline < now: # jika deadline sudah overdue, urgensinya paling tinggi
            urgency = 0
        elif days_until == 0: # jika deadline hari ini dan belum lewat, urgensinya 1
            urgency = 1
        elif days_until == 1: # jika deadline besok, urgensinya 2
            urgency = 2
        elif days_until == 2: # jika deadline 2 hari lagi, urgensinya 3
            urgency = 3
        elif days_until == 3: # jika deadline 3 hari lagi, urgensinya 4
            urgency = 4

        reminders.append({ # menambahkan dict berisi judul, deadline, dan tingkat urgensi ke list reminder
            "title": task.get("title"),
            "deadline": deadline,
            "urgency": urgency
        })

    sorted_reminders = sorted( # mengurutkan list reminder berdasarkan urgensi terkecil, lalu deadline paling awal
        reminders,
        key=lambda reminder: (
            reminder["urgency"],
            reminder["deadline"]
        )
    )

    if sorted_reminders: # jika list reminder ada isinya, akan di return elemen paling pertama
        return sorted_reminders[0]

    return None # jika list kosong (tidak ada reminder), fungsi akan mengembalikan None


def get_deadline_message(reminder): # mendefinisikan fungsi untuk menampilkan teks
    if reminder is None:
        return "Aman bro, belum ada tugas yang manggil-manggil 👀"

    title = reminder["title"] # mengambil judul tugas dari sebuah reminder
    urgency = reminder["urgency"] # mengambil tingkat urgensi dari sebuah reminder

    if urgency == 0:
        return f"Not me seeing {title} masih belom kelar 💀"

    elif urgency == 1:
        return f"Hari ini deadline {title}, gas submit sebelum lupa!"

    elif urgency == 2:
        return f"Besok deadline {title}! Jangan bilang baru mau mulai 😭"

    elif urgency == 3:
        return f"Deadline {title} 2 hari lagi?? Chat, we're cooked 💀"

    elif urgency == 4:
        return f"Hei, deadline {title} 3 hari lagi, lock in yuk 🔥"
from datetime import datetime # mengimpor datetime untuk membandingkan tanggal

def get_deadline_reminders(data, now): # mendefinisikan fungsi untuk reminder deadline
    tasks = data.get("tasks", []) # mengambil data tugas, kalau tidak ada disimpan list kosong

    reminders = [] # membuat list kosong untuk menampung semua reminder

    for task in tasks:
        if task.get("completed", False): # jika tugas sudah selesai, tidak akan diberi reminder
            continue

        deadline = task.get("deadline", None) # menyimpan deadline sebuah tugas ke variabel deadline, kalau tidak ada disimpan None

        if deadline is None: # jika tidak ada deadline, tidak akan diberi reminder
            continue

        if "T" not in deadline: # kalau user tidak menginput jam deadline, akan menggunakan tanggal deadline dan jam 23:59
            deadline = datetime.combine(
                datetime.fromisoformat(deadline).date(),
                datetime.strptime("23:59", "%H:%M").time()
            )
        else: # kalau user menginput jam deadline, tanggal dan jam tersebut akan diubah ke objek datetime agar dapat dibandingkan
            deadline = datetime.fromisoformat(deadline)

        days_until = (deadline.date() - now.date()).days # mengambil selisih hari deadline dan hari ini

        if days_until > 3: # jika deadline masih lebih dari 3 hari, tidak akan ditampilkan reminder
            continue

        if deadline < now: # jika deadline sudah overdue, urgensinya paling tinggi
            urgency = 0

        elif days_until == 0: # # jika deadline hari ini dan belum lewat, urgensinya 1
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

    sorted_reminders = sorted(reminders, key=lambda reminder: (reminder["urgency"],  reminder["deadline"]))
    # mengurutkan list reminder berdasarkan urgensi terkecil, lalu deadline paling awal
    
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
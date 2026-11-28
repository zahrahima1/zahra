# [DILUAR MODUL] Module Import (json, os, secrets, uuid, shutil, pathlib, datetime) & __future__
from __future__ import annotations
import json, os, secrets, uuid, shutil
from pathlib import Path
from datetime import datetime, date, timedelta

# [DILUAR MODUL] Pathlib (manipulasi path direktori/file modern)
ROOT = Path(__file__).resolve().parent
DB_DIR, DB_FILE = ROOT / "database", ROOT / "database" / "hotel_nusantara.json"
DATE_FMT, NOW_FMT = "%Y-%m-%d", "%Y-%m-%d %H:%M:%S"

# [MATERI: Dictionary & List] Nested dictionary berisi konfigurasi kamar & profil hotel
ROOM_TYPES = {
    "Standard": {"capacity": 2, "price": 500_000, "late_fee": 20_000},
    "Deluxe":   {"capacity": 3, "price": 750_000, "late_fee": 40_000},
    "Suite":    {"capacity": 4, "price": 1_200_000, "late_fee": 60_000},
}
HOTEL = {
    "name": "Hotel Nusantara", "rating": "Bintang 3",
    "address": "Jl. Teuku Umar No. 1, Bangkalan, Jawa Timur",
    "phone": "031-1234567", "email": "info@hotelnusantara.example", "reception": "Buka 24 jam",
    "facilities": ["Wi-Fi gratis", "Parkir", "Kolam renang", "Room service", "AC dan TV di setiap kamar"]
}
PAYMENT_TIMEOUT_HOURS, DP_PERCENT = 2, 0.30
ROOM_FACILITIES = ["AC", "TV", "Wi-Fi gratis"]  # [MATERI: List]
CODE_ALPHABET, CODE_LENGTH = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789", 4
PASSWORD_RULE = "min. 8 karakter: huruf besar, huruf kecil, angka, dan simbol"

# [MATERI: Fungsi] Definisi fungsi dengan parameter & return value
def generate_short_code(existing_codes):
    # [MATERI: Himpunan / Set] Set comprehension untuk menyimpan kode unik tanpa duplikat
    normalized = {str(code).upper() for code in existing_codes if code}
    # [MATERI: Looping (while)] Perulangan tak terbatas hingga kode unik ditemukan
    while True:
        # [DILUAR MODUL] Generator expression + secrets.choice() untuk acak kriptografis
        code = "".join(secrets.choice(CODE_ALPHABET) for _ in range(CODE_LENGTH))
        # [MATERI: Penyeleksian Kondisi (if) & Himpunan (not in)]
        if code not in normalized:
            return code

def now(): return datetime.now()
def stamp(): return now().strftime(NOW_FMT)
def money(value): return "Rp" + f"{int(value):,}".replace(",", ".")  # [DILUAR MODUL] F-string thousand separator
def pause(): input("\nTekan ENTER untuk melanjutkan...")
def clear(): os.system("cls" if os.name == "nt" else "clear")  # [MATERI: Penyeleksian Kondisi (ternary)]

def header(title):
    clear()
    # [MATERI: Operator Aritmatika (*)] Perkalian string untuk membuat garis batas
    print("=" * 72 + "\n                         HOTEL NUSANTARA\n                 SISTEM RESERVASI HOTEL - CLI\n" + "=" * 72)
    print(title.center(72) + "\n" + "-" * 72)

def ask(prompt, required=True):
    # [MATERI: Looping (while) & Penyeleksian Kondisi (if)] Validasi input wajib isi
    while True:
        value = input(prompt).strip()
        if value or not required: return value
        print("Input wajib diisi.")

def ask_int(prompt, minimum=None, maximum=None):
    while True:
        raw = ask(prompt)
        # [MATERI: Try-Except Penanganan Error] Menangani konversi integer & batas nilai
        try:
            value = int(raw)
            if (minimum is not None and value < minimum) or (maximum is not None and value > maximum):
                raise ValueError  # [DILUAR MODUL] Memicu exception secara manual (raise)
            return value
        except ValueError:
            print("Masukkan angka yang valid.")

def money_input(prompt):
    while True:
        raw = ask(prompt).replace(".", "").replace(",", "")
        if raw.isdigit() and int(raw) >= 0: return int(raw)
        print("Masukkan nominal angka yang valid.")

def visible_password(prompt="Password: "): return ask(prompt)

def password_error(password):
    # [MATERI: Penyeleksian Kondisi (if bertingkat)] Validasi syarat kompleksitas password
    if len(password) < 8: return "Password minimal 8 karakter."
    # [DILUAR MODUL] Fungsi built-in any() dengan generator expression
    if any(ch.isspace() for ch in password): return "Password tidak boleh mengandung spasi."
    if not any(ch.isupper() for ch in password): return "Password harus mengandung huruf besar (A-Z)."
    if not any(ch.islower() for ch in password): return "Password harus mengandung huruf kecil (a-z)."
    if not any(ch.isdigit() for ch in password): return "Password harus mengandung angka (0-9)."
    if not any(not ch.isalnum() for ch in password): return "Password harus mengandung simbol (contoh: ! @ # $ % & *)."
    return None

def verify_password(password, record):
    # [DILUAR MODUL] isinstance() & secrets.compare_digest()
    return isinstance(record, str) and secrets.compare_digest(password, record)

def default_database():
    admins = [
        {"id": "ADM001", "username": "admin", "name": "Administrator Utama", "password": "AdminHotel#123", "role": "admin", "active": True},
        {"id": "ADM002", "username": "admin2", "name": "Administrator 2", "password": "Admin2Hotel#123", "role": "admin", "active": True},
    ]
    rooms, number = [], 101
    # [MATERI: Pola & Struktur Perulangan (nested loop) + Tuple] Perulangan bersarang dari tuple bertingkat
    for kind, count in (("Standard", 5), ("Deluxe", 3), ("Suite", 2)):
        for _ in range(count):
            rooms.append({"id": f"ROOM-{number}", "number": str(number), "type": kind, "status": "aktif", "facilities": ROOM_FACILITIES.copy()})
            number += 1  # [MATERI: Operator Aritmatika (+=)]
    return {
        "admins": admins, "guests": [], "rooms": rooms, "reservations": [],
        "payments": [], "refunds": [], "activity_logs": [], "schema_version": 3,
        "password_policy": "Semua password disimpan sebagai teks biasa (plaintext), tanpa hash.",
        "code_policy": "Kode booking dan pembayaran menggunakan 4 karakter unik."
    }

def load_db():
    DB_DIR.mkdir(exist_ok=True)
    if not DB_FILE.exists(): save_db(default_database())
    # [MATERI: Try-Except Penanganan Error] Menangani file JSON rusak / error I/O
    try:
        # [DILUAR MODUL] Context manager (with open) & json.load()
        with DB_FILE.open("r", encoding="utf-8") as f: data = json.load(f)
        # [MATERI: Tuple & Looping (for)] Inisialisasi key default
        for key in ("admins", "guests", "rooms", "reservations", "payments", "refunds", "activity_logs"):
            data.setdefault(key, [])
        # [DILUAR MODUL] next() dengan generator expression untuk pencarian cepat
        legacy = next((a for a in data["admins"] if a.get("username", "").lower() == "resepsionis"), None)
        admin2 = next((a for a in data["admins"] if a.get("username", "").lower() == "admin2"), None)
        if legacy:
            if admin2 is None:
                legacy.update({"username": "admin2", "name": "Administrator 2", "password": "Admin2Hotel#123", "active": True})
            else:
                data["admins"].remove(legacy)
                admin2.update({"name": "Administrator 2", "password": "Admin2Hotel#123", "active": True})
            save_db(data)
        elif admin2:
            admin2.update({"password": "Admin2Hotel#123", "name": "Administrator 2", "active": True}); save_db(data)

        pwd_changed = False
        # [MATERI: Operator List (+)] Menggabungkan list admins dan guests untuk iterasi
        for acc in data["admins"] + data["guests"]:
            if not isinstance(acc.get("password"), str):
                acc["password"], acc["active"], pwd_changed = "", False, True
        for room in data["rooms"]: room.setdefault("facilities", ROOM_FACILITIES.copy())
        for res in data["reservations"]:
            res.setdefault("room_numbers", [str(res.get("room_number", "-"))])
            res.setdefault("room_types", [res.get("room_type", "-")])
            res.setdefault("room_count", len(res["room_numbers"]))
        data["schema_version"] = max(int(data.get("schema_version", 1)), 3)
        data["password_policy"] = "Semua password disimpan sebagai teks biasa (plaintext), tanpa hash."
        if pwd_changed: save_db(data)
        return data
    except (json.JSONDecodeError, OSError) as exc:
        backup = DB_FILE.with_suffix(".corrupt.json"); shutil.copy2(DB_FILE, backup)
        raise RuntimeError(f"Database JSON rusak. Salinan dibuat di {backup.name}. Detail: {exc}")

def save_db(db):
    DB_DIR.mkdir(exist_ok=True); temp = DB_FILE.with_suffix(".tmp")
    with temp.open("w", encoding="utf-8") as f: json.dump(db, f, ensure_ascii=False, indent=2)
    temp.replace(DB_FILE)

def readable_action(action):
    # [MATERI: Dictionary] Pemetaan kode aksi ke label teks
    return {
        "REGISTER": "Mendaftarkan akun tamu", "LOGIN": "Masuk ke sistem", "LOGOUT": "Keluar dari sistem",
        "CREATE_RESERVATION": "Membuat reservasi", "UPDATE_RESERVATION": "Mengubah reservasi",
        "CANCEL_RESERVATION": "Membatalkan reservasi", "PAYMENT_SUCCESS": "Pembayaran berhasil",
        "PAYMENT_SUBMITTED": "Mengirim pembayaran untuk diverifikasi", "PAYMENT_REJECTED": "Pembayaran ditolak",
        "CHECK_IN": "Memproses check-in", "CHECK_OUT": "Memproses check-out", "ADD_ROOM": "Menambahkan kamar",
        "MANAGE_ROOM": "Mengelola data kamar", "MANAGE_GUEST": "Mengelola data tamu",
        "UPDATE_PROFILE": "Memperbarui profil tamu", "PROCESS_REFUND": "Memproses pengembalian dana",
        "BOOKING_EXPIRED": "Reservasi kedaluwarsa otomatis",
    }.get(action, action.replace("_", " ").title())

def log_activity(db, actor, action, detail=""):
    db["activity_logs"].append({
        "id": "LOG-" + uuid.uuid4().hex[:8].upper(), "time": stamp(),
        "actor": actor, "action": action, "activity": readable_action(action), "detail": str(detail)
    })
    save_db(db)

# [MATERI: Operator Aritmatika (+)] Penambahan nomor urut ID
def next_id(prefix, items): return f"{prefix}-{len(items)+1:05d}"
def find_guest(db, username): return next((g for g in db["guests"] if g["username"].lower() == username.lower()), None)
def find_guest_by_email(db, email): return next((g for g in db["guests"] if g.get("email", "").lower() == email.strip().lower()), None)
def find_room(db, number): return next((r for r in db["rooms"] if r["number"] == str(number)), None)
def find_reservation(db, code): return next((r for r in db["reservations"] if r["code"].upper() == code.upper()), None)
def parse_date(value): return datetime.strptime(value, DATE_FMT).date()

def valid_date(prompt):
    while True:
        raw = ask(prompt + " (YYYY-MM-DD): ")
        # [MATERI: Try-Except Penanganan Error] Validasi format tanggal
        try:
            result = parse_date(raw)
            if result < date.today():
                print("Tanggal tidak boleh berada di masa lalu."); continue
            return result
        except ValueError:
            print("Format tanggal salah. Contoh: 2026-12-31")

def reservation_room_numbers(r):
    nums = r.get("room_numbers")
    return [str(n) for n in nums] if isinstance(nums, list) and nums else [str(r.get("room_number", ""))]

def reservation_room_types(r):
    types = r.get("room_types")
    return types if isinstance(types, list) and types else [r.get("room_type", "Standard")]

def reservation_conflict(db, room, checkin, checkout, exclude_code=None):
    for r in db["reservations"]:
        # [MATERI: Tuple & Penyeleksian Kondisi] Cek status yang diabaikan
        if room["number"] not in reservation_room_numbers(r) or r["code"] == exclude_code or r["status"] in ("dibatalkan", "kedaluwarsa", "selesai"):
            continue
        start, end = parse_date(r["checkin"]), parse_date(r["checkout"])
        if checkin < end and start < checkout: return True
    return False

def available_rooms(db, kind, checkin, checkout):
    # [DILUAR MODUL] List comprehension dengan kondisi ganda
    return [r for r in db["rooms"] if r["type"] == kind and r["status"] == "aktif" and not reservation_conflict(db, r, checkin, checkout)]

# [MATERI: Operator Aritmatika (*, -, +, //, /)] Perhitungan biaya, DP, refund, & denda keterlambatan
def reservation_total(room, nights): return ROOM_TYPES[room["type"]]["price"] * nights
def calculate_dp(total): return round(int(total) * DP_PERCENT)

def calculate_refund(paid, hours_before):
    paid = int(paid)
    if paid > 0 and hours_before > 24:
        admin_fee = round(paid * 0.10)
        return paid - admin_fee, admin_fee  # [MATERI: Tuple] Mengembalikan 2 nilai sekaligus
    return 0, 0

def calculate_late_checkout_fee(room_types, actual, scheduled):
    late_minutes = max(0, int((actual - scheduled).total_seconds() / 60))
    # [MATERI: Operator Aritmatika (+ dan //)] Pembulatan jam keterlambatan ke atas
    billable_hours = 0 if late_minutes <= 50 else (late_minutes + 59) // 60
    hourly_rate = sum(ROOM_TYPES[k]["late_fee"] for k in room_types if k in ROOM_TYPES)
    return late_minutes, billable_hours, hourly_rate, billable_hours * hourly_rate

def apply_verified_payment(res, payment, admin_username):
    payment.update({"status": "berhasil", "verified_by": admin_username, "verified_at": stamp()})
    res["paid"] = int(res.get("paid", 0)) + int(payment["amount"])  # [MATERI: Operator Aritmatika (+)]
    # [MATERI: Penyeleksian Kondisi (if-elif)] Pembaruan status berdasarkan total bayar
    if res["paid"] >= res["total"]: res["status"] = "terkonfirmasi_lunas"
    elif res["paid"] >= res["dp_required"]: res["status"] = "terkonfirmasi"
    res["updated_at"] = stamp()

def expire_unpaid(db):
    changed = False
    for r in db["reservations"]:
        if r["status"] == "menunggu_dp":
            created = datetime.strptime(r["created_at"], NOW_FMT)
            has_pending = any(p.get("reservation_code") == r["code"] and p.get("status") == "menunggu_verifikasi" for p in db["payments"])
            if not has_pending and now() - created >= timedelta(hours=PAYMENT_TIMEOUT_HOURS):
                r["status"], r["updated_at"], changed = "kedaluwarsa", stamp(), True
                for p in db["payments"]:
                    if p.get("reservation_code") == r["code"] and p.get("status") == "menunggu_verifikasi":
                        p["status"] = "kedaluwarsa"
                db["activity_logs"].append({"id": "LOG-" + uuid.uuid4().hex[:8].upper(), "time": stamp(), "actor": "SYSTEM", "action": "BOOKING_EXPIRED", "detail": f"Reservasi {r['code']} kedaluwarsa otomatis"})
    if changed: save_db(db)

def hotel_info():
    header("INFORMASI HOTEL")
    print(f"{HOTEL['name']} ({HOTEL['rating']})\nHotel nyaman di pusat kota dengan layanan ramah dan harga terjangkau.\n")
    print(f"Alamat       : {HOTEL['address']}\nTelepon      : {HOTEL['phone']}\nEmail        : {HOTEL['email']}\nResepsionis  : {HOTEL['reception']}\n\nFASILITAS")
    for item in HOTEL["facilities"]: print(" •", item)
    print("\nTIPE KAMAR")
    for kind, info in ROOM_TYPES.items(): print(f" • {kind:10} | Maks. {info['capacity']} orang | {money(info['price'])}/malam")
    print("\nKEBIJAKAN UTAMA\n • Check-in mulai 14.00; check-out paling lambat 12.00.\n • DP 30% untuk konfirmasi; batas pembayaran 2 jam sejak booking.\n • Pelunasan dilakukan saat check-in sebelum kunci diserahkan.\n • Pembatalan >24 jam sebelum check-in: DP kembali setelah potongan admin 10%.\n • Pembatalan <=24 jam atau no-show: DP hangus.\n • Identitas KTP/paspor asli wajib ditunjukkan saat check-in.\n\nLARANGAN")
    for item in [
        "Merokok di kamar/area bebas rokok.", "Membawa hewan peliharaan.", "Membawa narkoba atau minuman keras ilegal.",
        "Membawa senjata atau barang berbahaya.", "Berjudi, melakukan tindakan asusila atau melanggar hukum.",
        "Memasak/menggunakan alat berdaya besar di kamar.", "Merusak fasilitas atau memindahtangankan reservasi tanpa izin."
    ]: print(" •", item)
    pause()

def validate_new_guest(db, username, email, nik, password):
    # [MATERI: Fungsi & Penyeleksian Kondisi] Pembantu validasi registrasi (online & offline)
    if find_guest(db, username) or any(a["username"].lower() == username.lower() for a in db["admins"]):
        return "Username sudah digunakan."
    if "@" not in email or "." not in email.split("@")[-1]: return "Format email tidak valid."
    if find_guest_by_email(db, email): return "Email sudah terdaftar."
    if not nik.isdigit() or len(nik) != 16: return "NIK harus terdiri dari 16 digit."
    return password_error(password)

def register(db):
    header("REGISTRASI AKUN TAMU")
    full_name, username, email, phone, nik = ask("Nama lengkap: "), ask("Username: "), ask("Email: ").lower(), ask("Nomor HP: "), ask("NIK: ")
    print(f"Syarat password: {PASSWORD_RULE}.")
    password = visible_password("Password (teks biasa): ")
    err = validate_new_guest(db, username, email, nik, password)
    if err: print(err); pause(); return
    if password != visible_password("Ulangi password: "): print("Konfirmasi password tidak cocok."); pause(); return
    db["guests"].append({"id": next_id("GST", db["guests"]), "username": username, "full_name": full_name, "email": email, "phone": phone, "nik": nik, "password": password, "active": True, "failed_bookings": 0, "created_at": stamp()})
    log_activity(db, username, "REGISTER", "Registrasi akun tamu")
    print("Registrasi berhasil. Silakan login."); pause()

def login(db):
    header("LOGIN")
    username, password = ask("Username: "), visible_password("Password: ")
    admin = next((a for a in db["admins"] if a["username"].lower() == username.lower()), None)
    if admin and admin["active"] and verify_password(password, admin["password"]):
        log_activity(db, username, "LOGIN", "Login admin"); admin_menu(db, admin); return
    guest = find_guest(db, username)
    if guest and guest["active"] and verify_password(password, guest["password"]):
        log_activity(db, username, "LOGIN", "Login tamu"); guest_menu(db, guest); return
    print("Login gagal. Periksa username/password atau status akun."); pause()

def guest_menu(db, guest):
    # [MATERI: Dictionary] Mapping pilihan menu ke fungsi handler
    actions = {
        "1": lambda: room_information(db), "2": lambda: check_availability(db),
        "3": lambda: create_reservation(db, guest), "4": lambda: guest_payment(db, guest),
        "5": lambda: guest_reservation_detail(db, guest), "6": lambda: guest_history(db, guest),
        "7": lambda: print_receipt(db, guest)
    }
    while True:
        expire_unpaid(db); header(f"MENU TAMU - {guest['username']}")
        print("1. Informasi kamar dan fasilitas\n2. Cek ketersediaan kamar\n3. Buat reservasi (dapat memilih beberapa kamar)\n4. Pembayaran reservasi\n5. Detail / batalkan reservasi\n6. Riwayat reservasi dan transaksi\n7. Cetak bukti reservasi\n8. Logout")
        choice = ask("Pilih menu: ")
        if choice == "8": log_activity(db, guest["username"], "LOGOUT", "Logout tamu"); break
        elif choice in actions: actions[choice]()
        else: print("Pilihan tidak tersedia."); pause()

def get_dates():
    checkin = valid_date("Tanggal check-in")
    while True:
        checkout = valid_date("Tanggal check-out")
        if checkout > checkin: return checkin, checkout
        print("Tanggal check-out harus setelah check-in.")

def room_information(db):
    header("INFORMASI KAMAR DAN FASILITAS")
    print("Daftar kamar beserta fasilitas yang tersedia pada setiap kamar.\n")
    # [DILUAR MODUL] sorted() dengan lambda key
    rooms = sorted(db["rooms"], key=lambda x: (int(x["number"]) if str(x["number"]).isdigit() else 999999, str(x["number"])))
    if not rooms: print("Belum ada data kamar.")
    for r in rooms:
        fac = r.get("facilities") or ROOM_FACILITIES
        print(f"Kamar {r['number']} | {r['type']} | {money(ROOM_TYPES[r['type']]['price'])}/malam\n  Fasilitas : {', '.join(fac)}\n  Status    : {'Aktif' if r.get('status') == 'aktif' else 'Maintenance'}\n" + "-" * 64)
    pause()

def check_availability(db):
    header("CEK KETERSEDIAAN KAMAR")
    checkin, checkout = get_dates(); kind = ask("Tipe kamar (Standard/Deluxe/Suite): ").title()
    if kind not in ROOM_TYPES: print("Tipe kamar tidak dikenal."); pause(); return
    rooms = available_rooms(db, kind, checkin, checkout)
    print(f"\nHasil untuk {kind}, {checkin} s.d. {checkout}:")
    if rooms:
        for r in rooms: print(f" • Kamar {r['number']} | {r['type']} | {money(ROOM_TYPES[kind]['price'])}/malam")
    else: print("Tidak ada kamar tersedia pada tanggal tersebut.")
    pause()

def register_guest_offline(db, admin_actor):
    print("\nPENDAFTARAN TAMU OFFLINE")
    full_name, username, email, phone, nik = ask("Nama lengkap tamu: "), ask("Username tamu: "), ask("Email tamu: ").lower(), ask("Nomor HP: "), ask("NIK (16 digit): ")
    print(f"Syarat password: {PASSWORD_RULE}.")
    password = visible_password("Password awal tamu (teks biasa): ")
    err = validate_new_guest(db, username, email, nik, password)
    if err: print(err); return None
    guest = {"id": next_id("GST", db["guests"]), "username": username, "full_name": full_name, "email": email, "phone": phone, "nik": nik, "password": password, "active": True, "failed_bookings": 0, "created_at": stamp(), "registered_offline_by": admin_actor}
    db["guests"].append(guest); log_activity(db, admin_actor, "REGISTER", f"Akun tamu offline dibuat untuk {username}")
    print(f"Akun tamu {username} berhasil didaftarkan."); return guest

def create_reservation(db, guest, admin_actor=None):
    header("BUAT RESERVASI MULTI-KAMAR")
    if not guest and admin_actor:
        print("Pilih data tamu:\n1. Gunakan tamu yang sudah terdaftar\n2. Daftarkan tamu baru secara offline")
        c = ask("Pilih: ")
        if c == "1":
            lookup = ask("Masukkan username atau email tamu: ")
            guest = find_guest(db, lookup) or find_guest_by_email(db, lookup)
            if not guest or not guest.get("active", True): print("Data tamu tidak ditemukan atau akun nonaktif."); pause(); return
        elif c == "2":
            guest = register_guest_offline(db, admin_actor)
            if not guest: pause(); return
        else: print("Pilihan tidak valid."); pause(); return
    elif not guest:
        lookup = ask("Username atau email tamu terdaftar: ")
        guest = find_guest(db, lookup) or find_guest_by_email(db, lookup)
        if not guest or not guest.get("active", True): print("Data tamu tidak ditemukan atau akun nonaktif."); pause(); return

    checkin, checkout = get_dates()
    room_type_options = list(ROOM_TYPES.keys())
    print("\nPILIH TIPE KAMAR")
    # [DILUAR MODUL] enumerate() untuk penomoran otomatis
    for idx, kind in enumerate(room_type_options, 1):
        info = ROOM_TYPES[kind]
        print(f"{idx}. {kind} | kapasitas maksimal {info['capacity']} orang | {money(info['price'])}/malam")
    selected_kind = room_type_options[ask_int("Pilih tipe kamar (1-3): ", 1, len(room_type_options)) - 1]
    available = sorted(available_rooms(db, selected_kind, checkin, checkout), key=lambda x: (x["type"], int(x["number"]) if str(x["number"]).isdigit() else 999999))
    if not available:
        print(f"Maaf, tidak ada kamar tipe {selected_kind} yang tersedia pada tanggal tersebut."); pause(); return

    print(f"\nKAMAR TIPE {selected_kind.upper()} YANG TERSEDIA")
    for r in available: print(f" • {r['number']} | {r['type']} | kapasitas {ROOM_TYPES[r['type']]['capacity']} orang | {money(ROOM_TYPES[r['type']]['price'])}/malam")
    print("\nMasukkan satu atau beberapa nomor kamar, pisahkan dengan koma.")
    selected_numbers = [p.strip() for p in ask("Nomor kamar: ").split(",") if p.strip()]
    # [MATERI: Himpunan / Set] Cek duplikasi nomor kamar dengan membandingkan len(list) vs len(set)
    if not selected_numbers or len(selected_numbers) != len(set(selected_numbers)):
        print("Pilihan kamar kosong atau terdapat nomor kamar duplikat."); pause(); return

    selected_rooms = []
    for number in selected_numbers:
        room = next((item for item in available if item["number"] == number), None)
        if not room: print(f"Kamar {number} tidak tersedia atau tidak dapat dipesan."); pause(); return
        selected_rooms.append(room)

    total_capacity = sum(ROOM_TYPES[r["type"]]["capacity"] for r in selected_rooms)
    guest_count = ask_int(f"Jumlah seluruh tamu (maks. {total_capacity} orang untuk {len(selected_rooms)} kamar): ", 1, total_capacity)
    nights = (checkout - checkin).days
    total = sum(reservation_total(r, nights) for r in selected_rooms)
    dp = calculate_dp(total)
    code = generate_short_code(r.get("code") for r in db["reservations"])
    room_numbers, room_types = [r["number"] for r in selected_rooms], [r["type"] for r in selected_rooms]

    res = {
        "code": code, "guest_id": guest["id"], "guest_username": guest["username"], "guest_name": guest.get("full_name", guest["username"]),
        "room_number": room_numbers[0], "room_type": room_types[0] if len(set(room_types)) == 1 else "Multi",
        "room_numbers": room_numbers, "room_types": room_types, "room_count": len(selected_rooms),
        "guest_count": guest_count, "checkin": checkin.isoformat(), "checkout": checkout.isoformat(),
        "nights": nights, "total": total, "dp_required": dp, "paid": 0, "status": "menunggu_dp",
        "created_at": stamp(), "updated_at": stamp(), "created_by": admin_actor or guest["username"], "checkin_at": None, "checkout_at": None
    }
    db["reservations"].append(res)
    log_activity(db, admin_actor or guest["username"], "CREATE_RESERVATION", f"Booking {code}; tamu {guest['username']}; kamar {', '.join(room_numbers)}; total {money(total)}")
    print(f"\nReservasi berhasil dibuat.\nKode booking : {code}\nNama tamu    : {res['guest_name']}\nJumlah kamar : {len(selected_rooms)}")
    for r in selected_rooms: print(f"  - Kamar {r['number']} ({r['type']})")
    print(f"Jumlah tamu  : {guest_count}\nTotal        : {money(total)}\nDP wajib     : {money(dp)}\nBatas DP     : {(now() + timedelta(hours=PAYMENT_TIMEOUT_HOURS)).strftime(NOW_FMT)}\nStatus       : Menunggu pembayaran DP dan verifikasi admin\n\nLanjutkan pembayaran melalui menu pembayaran.")
    pause()

def payment_for_reservation(db, res, actor, show_booking_code=False):
    if res["status"] not in ("menunggu_dp", "terkonfirmasi", "menunggu_pelunasan"):
        print("Reservasi tidak dapat dibayar pada status ini."); return
    remaining = res["total"] - res["paid"]  # [MATERI: Operator Aritmatika (-)]
    if remaining <= 0: print("Reservasi sudah lunas."); return
    pending = [p for p in db["payments"] if p.get("reservation_code") == res["code"] and p.get("status") == "menunggu_verifikasi"]
    if pending:
        print(f"Pembayaran sebelumnya masih menunggu verifikasi admin.\nKode pembayaran: {pending[-1].get('code', pending[-1].get('id', '-'))}")
        if show_booking_code: print("Kode booking   :", res["code"])
        return
    if show_booking_code: print("\n" + "=" * 52 + f"\nKODE BOOKING ANDA: {res['code']}\n" + "=" * 52)
    print(f"Total        : {money(res['total'])}\nSudah dibayar: {money(res['paid'])}\nSisa         : {money(remaining)}\n1. DP 30% (jika belum ada pembayaran)\n2. Bayar seluruh sisa tagihan")
    mode = ask("Pilih pembayaran: ")
    if mode == "1":
        if res["paid"] > 0: print("DP sudah dibayar. Pilih pelunasan."); return
        amount = res["dp_required"]
    elif mode == "2": amount = remaining
    else: print("Pilihan tidak valid."); return

    method = ask("Metode: 1. QRIS  2. Debit\nPilih metode: ")
    if method not in ("1", "2"): print("Metode tidak valid."); return
    method_name = "QRIS" if method == "1" else "Debit"
    payment_id = generate_short_code(p.get("code", p.get("id")) for p in db["payments"])
    db["payments"].append({"id": payment_id, "code": payment_id, "reservation_code": res["code"], "guest_id": res["guest_id"], "amount": amount, "method": method_name, "status": "menunggu_verifikasi", "created_at": stamp(), "verified_by": None, "submitted_by": actor})
    log_activity(db, actor, "PAYMENT_SUBMITTED", f"Pembayaran {payment_id} untuk booking {res['code']} menunggu verifikasi")
    print(f"\nPembayaran berhasil dikirim untuk diverifikasi admin.\nKode booking    : {res['code']}\nKode pembayaran: {payment_id}\nNominal         : {money(amount)}\nStatus          : Menunggu verifikasi admin")

def select_guest_reservation(db, guest, empty_msg, prompt_msg):
    # [MATERI: Fungsi] Menghilangkan duplikasi kode pemilihan booking milik tamu
    mine = [r for r in db["reservations"] if r["guest_id"] == guest["id"]]
    if not mine: print(empty_msg); pause(); return None
    print("DAFTAR KODE BOOKING ANDA")
    for item in mine: print(f"{item['code']} | {item.get('room_count', 1)} kamar | {item['checkin']} s.d. {item['checkout']} | {item['status']}")
    code = ask(prompt_msg)
    r = next((x for x in mine if x["code"].upper() == code.upper()), None)
    if not r: print("Reservasi tidak ditemukan."); pause()
    return r

def guest_payment(db, guest):
    header("PEMBAYARAN RESERVASI")
    r = select_guest_reservation(db, guest, "Belum ada reservasi yang dapat dibayar.", "Masukkan kode booking yang ingin dibayar: ")
    if r: payment_for_reservation(db, r, guest["username"], show_booking_code=True); save_db(db); pause()

def guest_reservation_detail(db, guest):
    header("DETAIL / PEMBATALAN RESERVASI")
    r = select_guest_reservation(db, guest, "Belum ada reservasi.", "Masukkan kode booking yang ingin dilihat/dibatalkan: ")
    if not r: return
    show_reservation(r); print(f"\nKODE BOOKING UNTUK PEMBATALAN: {r['code']}")
    if r["status"] not in ("dibatalkan", "kedaluwarsa", "selesai"):
        while True:
            conf = ask("Yakin ingin membatalkan reservasi (y/n)? ").lower()
            if conf in ("y", "n"): break
            print("Jawaban tidak valid. Masukkan y untuk ya atau n untuk tidak.")
        if conf == "y": cancel_reservation(db, r, guest["username"])
        else: print("Pembatalan dibatalkan. Reservasi tetap dipertahankan.")
    pause()

def show_reservation(r):
    nums, types = reservation_room_numbers(r), reservation_room_types(r)
    print("\n" + "-" * 60 + f"\n{'Kode booking':18}: {r.get('code', '-')}\n{'Tamu':18}: {r.get('guest_name', '-')}\n{'Jumlah kamar':18}: {len(nums)}")
    # [DILUAR MODUL] zip() untuk memasangkan dua list secara paralel
    for n, k in zip(nums, types): print(f"{'':18}  - Kamar {n} ({k})")
    print(f"{'Jumlah tamu':18}: {r.get('guest_count', '-')}\n{'Check-in':18}: {r.get('checkin', '-')}\n{'Check-out':18}: {r.get('checkout', '-')}\n{'Malam':18}: {r.get('nights', '-')}\n{'Total':18}: {money(r.get('total', 0))}\n{'Dibayar':18}: {money(r.get('paid', 0))}\n{'Status':18}: {r.get('status', '-')}\n" + "-" * 60)

def cancel_reservation(db, r, actor):
    if r["status"] in ("dibatalkan", "kedaluwarsa", "selesai", "sedang_menginap"):
        print("Reservasi tidak dapat dibatalkan pada status ini."); return
    hours_before = (datetime.combine(parse_date(r["checkin"]), datetime.min.time()) - now()).total_seconds() / 3600
    paid = r["paid"]
    # [MATERI: Tuple Unpacking] Menerima dua nilai kembalian dari fungsi
    refund_amount, admin_fee = calculate_refund(paid, hours_before)
    if paid:
        if refund_amount:
            db["refunds"].append({"id": "REF-" + uuid.uuid4().hex[:8].upper(), "reservation_code": r["code"], "amount": refund_amount, "admin_fee": admin_fee, "status": "menunggu_proses", "created_at": stamp(), "processed_at": None})
            print(f"Pembatalan memenuhi syarat refund setelah potongan admin 10%.\nEstimasi refund: {money(refund_amount)} (diproses admin 3-7 hari kerja)")
        else: print("Pembatalan <=24 jam: pembayaran DP hangus.")
    r["status"], r["updated_at"] = "dibatalkan", stamp()
    for p in db["payments"]:
        if p.get("reservation_code") == r["code"] and p.get("status") == "menunggu_verifikasi": p["status"] = "dibatalkan"
    log_activity(db, actor, "CANCEL_RESERVATION", f"{r['code']} refund {money(refund_amount)}"); save_db(db)

def guest_history(db, guest):
    header("RIWAYAT TAMU")
    mine = [r for r in db["reservations"] if r["guest_id"] == guest["id"]]
    print("RIWAYAT RESERVASI")
    if not mine: print("Belum ada reservasi.")
    for r in mine: print(f"{r['code']} | {r['checkin']} - {r['checkout']} | kamar {', '.join(reservation_room_numbers(r))} | {r['status']}")
    payments = [p for p in db["payments"] if p["guest_id"] == guest["id"]]
    print("\nRIWAYAT TRANSAKSI")
    if not payments: print("Belum ada transaksi.")
    for p in payments: print(f"Kode pembayaran: {p.get('code', p['id'])} | Booking: {p['reservation_code']} | {money(p['amount'])} | {p['method']} | {p['status']}")
    pause()

def print_receipt(db, guest=None, res=None):
    header("BUKTI RESERVASI / INVOICE")
    if res is None:
        if guest is not None:
            res = select_guest_reservation(db, guest, "Belum ada reservasi.", "Masukkan kode booking yang ingin dicetak: ")
            if not res: return
        else:
            res = find_reservation(db, ask("Masukkan kode booking: "))
    if not res or (guest and res["guest_id"] != guest["id"]): print("Reservasi tidak ditemukan."); pause(); return
    if guest is None: print("\n" + "=" * 54 + f"\nKODE BOOKING INVOICE: {res['code']}\n" + "=" * 54)
    show_reservation(res)
    print(f"Hotel : {HOTEL['name']}\nAlamat: {HOTEL['address']}\n\nPembayaran:")
    payments = [p for p in db["payments"] if p["reservation_code"] == res["code"]]
    if not payments: print(" Belum ada pembayaran.")
    for p in payments: print(f" {p.get('code', p['id'])} | {p['created_at']} | {p['method']} | {money(p['amount'])} | {p['status']}")
    filename = ROOT / f"bukti_{res['code']}.txt"
    with filename.open("w", encoding="utf-8") as f:
        f.write(f"BUKTI RESERVASI - {HOTEL['name']}\nKode booking: {res['code']}\nTamu: {res['guest_name']}\nJumlah kamar: {len(reservation_room_numbers(res))}\n")
        for n, k in zip(reservation_room_numbers(res), reservation_room_types(res)): f.write(f"Kamar: {n} ({k})\n")
        f.write(f"Check-in: {res['checkin']}\nCheck-out: {res['checkout']}\nTotal: {money(res['total'])}\nDibayar: {money(res['paid'])}\nStatus: {res['status']}\n\nPEMBAYARAN\n")
        for p in payments: f.write(f"{p.get('code', p['id'])} | {p['method']} | {money(p['amount'])} | {p['status']}\n")
    print(f"\nBukti tersimpan ke file: {filename.name}"); pause()

def admin_menu(db, admin):
    actions = {
        "1": lambda: admin_reservations(db, admin), "2": lambda: room_menu(db, admin),
        "3": lambda: guest_management(db, admin), "4": lambda: checkin_process(db, admin),
        "5": lambda: payment_refund_menu(db, admin), "6": lambda: checkout_process(db, admin),
        "7": lambda: admin_history(db), "8": lambda: reports(db),
        "9": lambda: print_receipt(db), "10": lambda: activity_logs(db)
    }
    while True:
        expire_unpaid(db); header(f"MENU ADMIN/RESEPSIONIS - {admin['name']}")
        print("1. Kelola reservasi\n2. Kelola kamar\n3. Kelola data tamu\n4. Proses check-in\n5. Pembayaran dan refund\n6. Proses check-out\n7. Riwayat reservasi dan transaksi\n8. Laporan hotel\n9. Cetak invoice reservasi\n10. Log aktivitas\n11. Logout")
        choice = ask("Pilih menu: ")
        if choice == "11": log_activity(db, admin["username"], "LOGOUT", "Logout admin"); break
        elif choice in actions: actions[choice]()
        else: print("Pilihan tidak tersedia."); pause()

def admin_reservations(db, admin):
    while True:
        header("KELOLA RESERVASI")
        print("1. Lihat semua daftar reservasi\n2. Buat reservasi multi-kamar\n3. Ubah tanggal reservasi\n4. Batalkan reservasi\n5. Kembali")
        choice = ask("Pilih: ")
        if choice == "1": admin_reservation_directory(db)
        elif choice == "2": create_reservation(db, None, admin["username"])
        elif choice == "3":
            r = find_reservation(db, ask("Kode booking: "))
            if not r: print("Reservasi tidak ditemukan.")
            elif r["status"] in ("sedang_menginap", "selesai", "dibatalkan"): print("Status reservasi tidak dapat diubah.")
            else:
                print(f"Kode booking: {r['code']}\nTanggal lama: {r['checkin']} - {r['checkout']}")
                ci, co = get_dates()
                room_list = [find_room(db, n) for n in reservation_room_numbers(r)]
                if any(rm is None or reservation_conflict(db, rm, ci, co, r["code"]) for rm in room_list):
                    print("Salah satu kamar bentrok atau tidak tersedia pada tanggal baru.")
                else:
                    r["checkin"], r["checkout"], r["nights"] = ci.isoformat(), co.isoformat(), (co - ci).days
                    r["total"] = sum(reservation_total(rm, r["nights"]) for rm in room_list)
                    r["dp_required"], r["updated_at"] = round(r["total"] * DP_PERCENT), stamp()
                    log_activity(db, admin["username"], "UPDATE_RESERVATION", r["code"])
                    save_db(db); print("Reservasi diperbarui. Periksa kembali kebutuhan pembayaran.")
            pause()
        elif choice == "4":
            r = find_reservation(db, ask("Kode booking: "))
            if r:
                print("Kode booking yang akan dibatalkan:", r["code"]); show_reservation(r)
                if ask("Lanjutkan pembatalan? (y/n): ").lower() == "y": cancel_reservation(db, r, admin["username"])
            else: print("Reservasi tidak ditemukan.")
            pause()
        elif choice == "5": return
        else: print("Pilihan salah."); pause()

def admin_reservation_directory(db):
    page_size, reservations = 10, sorted(db["reservations"], key=lambda r: r.get("created_at", ""), reverse=True)
    if not reservations: header("DAFTAR SEMUA RESERVASI"); print("Belum ada data reservasi."); pause(); return
    # [MATERI: Operator Aritmatika (+, -, //)] Perhitungan jumlah halaman paginasi
    pages, page = (len(reservations) + page_size - 1) // page_size, 1
    while True:
        header("DAFTAR SEMUA RESERVASI")
        print(f"Total: {len(reservations)} reservasi | Halaman {page}/{pages} | Maksimal {page_size} data per halaman\n")
        start = (page - 1) * page_size
        # [DILUAR MODUL] List slicing [start:start + page_size]
        for idx, item in enumerate(reservations[start:start + page_size], start + 1):
            print(f"{idx}. {item.get('code', '-')} | {item.get('guest_name', '-')} | Kamar {', '.join(reservation_room_numbers(item))} | {item.get('checkin', '-')} s.d. {item.get('checkout', '-')} | {item.get('status', '-')}")
        print("\nN = halaman berikutnya | P = halaman sebelumnya | D = detail booking | Q = kembali")
        action = ask("Pilihan: ").lower()
        if action == "n" and page < pages: page += 1
        elif action == "p" and page > 1: page -= 1
        elif action == "d":
            item = find_reservation(db, ask("Masukkan kode booking untuk melihat detail: "))
            if item: show_reservation(item)
            else: print("Kode booking tidak ditemukan.")
            pause()
        elif action == "q": return
        else: print("Pilihan tidak tersedia atau sudah di batas halaman."); pause()

def print_room_table(db):
    headers = ["No.", "Nomor Kamar", "Tipe Kamar", "Status"]
    rooms = sorted(db["rooms"], key=lambda x: x["number"])
    if not rooms: print("Belum ada data kamar."); return
    rows = [[str(i), str(r["number"]), r["type"], "Aktif" if r.get("status") == "aktif" else "Maintenance"] for i, r in enumerate(rooms, 1)]
    widths = [max(len(headers[i]), *(len(row[i]) for row in rows)) for i in range(4)]
    border = "+" + "+".join("-" * (w + 2) for w in widths) + "+"
    print(border + "\n|" + "|".join(" " + headers[i].ljust(widths[i]) + " " for i in range(4)) + "|\n" + border)
    for row in rows: print("|" + "|".join(" " + row[i].ljust(widths[i]) + " " for i in range(4)) + "|")
    print(border)

def room_menu(db, admin):
    while True:
        header("KELOLA KAMAR")
        print("1. Tambah satu kamar\n2. Tambah kamar sekaligus\n3. Ubah data kamar\n4. Ubah status kamar\n5. Hapus kamar\n6. Kembali")
        choice = ask("Pilih: ")
        if choice in ("1", "2"):
            count = 1 if choice == "1" else ask_int("Jumlah kamar (maks. 50): ", 1, 50)
            added = 0
            # [MATERI: Looping (for dengan range)]
            for _ in range(count):
                number = ask("Nomor kamar: ")
                if not number.isdigit() or find_room(db, number): print("Nomor kamar tidak valid atau sudah terdaftar, dilewati."); continue
                kind = ask("Tipe (Standard/Deluxe/Suite): ").title()
                if kind not in ROOM_TYPES: print("Tipe tidak valid, dilewati."); continue
                db["rooms"].append({"id": "ROOM-" + uuid.uuid4().hex[:7].upper(), "number": number, "type": kind, "status": "aktif", "facilities": ROOM_FACILITIES.copy()})
                added += 1
            log_activity(db, admin["username"], "ADD_ROOM", f"{added} kamar ditambahkan"); save_db(db); print(f"{added} kamar berhasil ditambahkan."); pause()
        elif choice in ("3", "4", "5"):
            header("PILIH KAMAR"); print_room_table(db)
            number = ask("\nMasukkan nomor kamar sesuai daftar: "); room = find_room(db, number)
            if not room: print("Kamar tidak ditemukan."); pause(); continue
            has_active = any(number in reservation_room_numbers(x) and x["status"] not in ("dibatalkan", "kedaluwarsa", "selesai") for x in db["reservations"])
            if choice == "3":
                print(f"Kamar terpilih: {room['number']} | {room['type']}")
                kind = ask("Tipe baru (Standard/Deluxe/Suite): ").title()
                if kind in ROOM_TYPES: room["type"] = kind; print("Data kamar berhasil diubah.")
                else: print("Tipe tidak valid.")
            elif choice == "4":
                print("Status saat ini:", "Aktif" if room["status"] == "aktif" else "Maintenance")
                action = ask("1. Aktif\n2. Maintenance\nPilih status baru: ")
                if action == "1": room["status"] = "aktif"; print("Status kamar sekarang: Aktif")
                elif action == "2":
                    if has_active: print("Kamar sedang ditempati dan tidak dapat diubah menjadi maintenance.")
                    else: room["status"] = "maintenance"; print("Status kamar sekarang: Maintenance")
                else: print("Pilihan tidak valid.")
            else:
                if has_active: print("Kamar masih terkait reservasi aktif, tidak dapat dihapus.")
                elif ask(f"Yakin ingin menghapus kamar {number}? (y/n): ").lower() == "y": db["rooms"].remove(room); print("Kamar berhasil dihapus.")
                else: print("Penghapusan dibatalkan.")
            log_activity(db, admin["username"], "MANAGE_ROOM", f"Kamar {number}"); save_db(db); pause()
        elif choice == "6": return
        else: print("Pilihan tidak tersedia."); pause()

def guest_management(db, admin):
    while True:
        header("KELOLA DATA TAMU")
        print("1. Daftar tamu\n2. Cari tamu (username/email)\n3. Ubah data tamu\n4. Aktifkan/nonaktifkan akun\n5. Reset password tamu\n6. Kembali")
        choice = ask("Pilih: ")
        if choice == "1":
            if not db["guests"]: print("Belum ada data tamu.")
            else:
                print(f"{'No.':<5} {'Username':<18} {'Email':<30} {'No. HP':<16} Status\n" + "-" * 85)
                for i, g in enumerate(db["guests"], 1):
                    print(f"{i:<5} {g['username']:<18} {g['email']:<30} {g['phone']:<16} {'Aktif' if g.get('active', True) else 'Nonaktif'}")
            pause()
        elif choice == "2":
            u_key = input("Username tamu (kosongkan jika mencari dengan email): ").strip()
            e_key = input("Email tamu (kosongkan jika mencari dengan username): ").strip()
            guest = find_guest(db, u_key) if u_key else (find_guest_by_email(db, e_key) if e_key else None)
            if guest:
                details = {k: v for k, v in guest.items() if k not in ("password", "active")}
                details["status_akun"] = "Aktif" if guest.get("active", True) else "Nonaktif"
                print(json.dumps(details, indent=2, ensure_ascii=False))
            else: print("Data tamu tidak ditemukan.")
            pause()
        elif choice in ("3", "4", "5"):
            search = ask("Masukkan username atau email tamu: " if choice == "3" else "Username tamu: ")
            guest = (find_guest(db, search) or find_guest_by_email(db, search)) if choice == "3" else find_guest(db, search)
            if not guest: print("Data tamu tidak ditemukan."); pause(); continue
            if choice == "3":
                # [MATERI: Tuple of Tuples & Looping] Iterasi pasangan field dan label
                for field, label in (("email", "Email"), ("phone", "Nomor HP"), ("nik", "NIK")):
                    val = input(f"{label} [{guest[field]}]: ").strip()
                    if val: guest[field] = val
            elif choice == "4":
                print(f"Status akun {guest['username']} saat ini: {'Aktif' if guest.get('active', True) else 'Nonaktif'}")
                action = ask("1. Aktifkan akun\n2. Nonaktifkan akun\n3. Kembali tanpa perubahan\nPilih tindakan: ")
                if action in ("1", "2"):
                    target = (action == "1")
                    label_act = "MENGAKTIFKAN" if target else "MENONAKTIFKAN"
                    if guest.get("active", True) == target: print(f"Akun sudah berstatus {'Aktif' if target else 'Nonaktif'}.")
                    elif ask(f"Yakin ingin {label_act} akun {guest['username']}? (y/n): ").lower() == "y":
                        guest["active"] = target; print(f"Akun berhasil {'diaktifkan' if target else 'dinonaktifkan'}.")
                    else: print("Perubahan dibatalkan.")
                else: print("Tidak ada perubahan status.")
            else:
                print(f"Syarat password: {PASSWORD_RULE}.")
                pwd = visible_password("Password sementara baru: "); err = password_error(pwd)
                if err: print(err)
                else: guest["password"] = pwd; print("Password berhasil direset.")
            log_activity(db, admin["username"], "MANAGE_GUEST", f"Menu {choice} untuk {guest['username']}"); save_db(db); pause()
        elif choice == "6": return
        else: print("Pilihan tidak tersedia."); pause()

def show_today_guests(db, mode):
    today = date.today().isoformat()
    label, key, statuses = ("check-in", "checkin", ("menunggu_dp", "menunggu_pelunasan", "terkonfirmasi", "terkonfirmasi_lunas")) if mode == "checkin" else ("check-out", "checkout", ("sedang_menginap",))
    items = [r for r in db["reservations"] if r.get(key) == today and r.get("status") in statuses]
    print(f"DAFTAR TAMU {label.upper()} HARI INI ({today})")
    if not items: print(f"Tidak ada tamu yang {label} pada hari itu."); return False
    for item in items: print(f"{item['code']} | {item.get('guest_name', '-')} | Kamar {', '.join(reservation_room_numbers(item))} | {item['status']}")
    print("-" * 60); return True

def checkin_process(db, admin):
    header("PROSES CHECK-IN")
    if not show_today_guests(db, "checkin"): pause(); return
    r = find_reservation(db, ask("Kode booking: "))
    if not r: print("Reservasi tidak ditemukan."); pause(); return
    show_reservation(r)
    if r["status"] not in ("terkonfirmasi", "terkonfirmasi_lunas"): print("Reservasi belum terkonfirmasi atau tidak memenuhi syarat check-in."); pause(); return
    if r["paid"] < r["total"]:
        print("Pelunasan wajib dilakukan sebelum kunci diserahkan."); payment_for_reservation(db, r, admin["username"])
        if r["paid"] < r["total"]: save_db(db); pause(); return
    if date.today() < parse_date(r["checkin"]): print("Belum memasuki tanggal check-in."); pause(); return
    if ask("Identitas asli (KTP/paspor) telah diverifikasi? (y/n): ").lower() != "y":
        print("Check-in dibatalkan: verifikasi identitas wajib."); pause(); return
    r.update({"status": "sedang_menginap", "checkin_at": stamp(), "updated_at": stamp()})
    log_activity(db, admin["username"], "CHECK_IN", r["code"]); save_db(db); print("Check-in berhasil."); pause()

def payment_refund_menu(db, admin):
    while True:
        header("VERIFIKASI PEMBAYARAN DAN REFUND")
        print("1. Verifikasi pembayaran yang menunggu\n2. Lihat riwayat pembayaran\n3. Proses refund\n4. Kembali")
        choice = ask("Pilih: ")
        if choice == "1":
            pending = [p for p in db["payments"] if p.get("status") == "menunggu_verifikasi" and (find_reservation(db, p.get("reservation_code", "")) or {}).get("status") in ("menunggu_dp", "terkonfirmasi", "menunggu_pelunasan")]
            if not pending: print("Tidak ada pembayaran yang perlu diverifikasi."); pause(); continue
            print("\nDAFTAR PEMBAYARAN YANG PERLU DIVERIFIKASI SAJA")
            for p in pending:
                res = find_reservation(db, p["reservation_code"])
                guest = next((g for g in db["guests"] if g.get("id") == p.get("guest_id")), None)
                print(f"Kode pembayaran: {p.get('code', p['id'])} | Kode booking: {p['reservation_code']}\nTamu: {(guest or {}).get('full_name', (guest or {}).get('username', '-'))} | Nominal: {money(p['amount'])} | Metode: {p['method']}")
                if res: print(f"Kamar: {', '.join(reservation_room_numbers(res))} | Tanggal: {res['checkin']} s.d. {res['checkout']}")
                print("-" * 62)
            p_code = ask("Masukkan kode pembayaran untuk diverifikasi (atau ENTER untuk kembali): ", required=False).upper()
            if not p_code: continue
            payment = next((p for p in pending if p.get("code", p.get("id", "")).upper() == p_code), None)
            if not payment: print("Pembayaran tidak ditemukan dalam daftar yang menunggu verifikasi."); pause(); continue
            res = find_reservation(db, payment["reservation_code"])
            print("\nKODE BOOKING:", payment["reservation_code"])
            if res: show_reservation(res)
            print(f"Nominal pembayaran: {money(payment['amount'])} | Metode: {payment['method']}")
            if ask("Konfirmasi pembayaran ini valid dan berhasil? (y/n): ").lower() == "y":
                if res: apply_verified_payment(res, payment, admin["username"])
                else: payment.update({"status": "berhasil", "verified_by": admin["username"], "verified_at": stamp()})
                log_activity(db, admin["username"], "PAYMENT_SUCCESS", f"Pembayaran {payment.get('code', payment['id'])} untuk booking {payment['reservation_code']} diverifikasi")
                save_db(db); print("Pembayaran berhasil diverifikasi.")
            else:
                payment.update({"status": "ditolak", "verified_by": admin["username"], "verified_at": stamp()})
                log_activity(db, admin["username"], "PAYMENT_REJECTED", f"Pembayaran {payment.get('code', payment['id'])} untuk booking {payment['reservation_code']} ditolak")
                save_db(db); print("Pembayaran ditolak. Tamu dapat mengirim ulang pembayaran.")
            pause()
        elif choice == "2":
            payments = sorted(db["payments"], key=lambda p: p.get("created_at", ""), reverse=True)
            if not payments: print("Belum ada data pembayaran.")
            for p in payments[:30]: print(f"{p.get('code', p['id'])} | Booking {p['reservation_code']} | {money(p['amount'])} | {p['status']} | {p['created_at']}")
            print("Menampilkan maksimal 30 transaksi terbaru."); pause()
        elif choice == "3":
            pending_ref = [i for i in db["refunds"] if i["status"] == "menunggu_proses"]
            if not pending_ref: print("Tidak ada refund yang menunggu proses."); pause(); continue
            for i in pending_ref: print(f"{i['id']} | Booking {i['reservation_code']} | {money(i['amount'])}")
            ref_id = ask("ID refund yang diproses: ")
            refund = next((i for i in pending_ref if i["id"] == ref_id), None)
            if refund:
                refund.update({"status": "diproses_admin", "processed_at": stamp()})
                log_activity(db, admin["username"], "PROCESS_REFUND", ref_id); save_db(db); print("Refund ditandai telah diproses admin.")
            else: print("Refund tidak ditemukan.")
            pause()
        elif choice == "4": return
        else: print("Pilihan tidak tersedia."); pause()

def checkout_process(db, admin):
    header("PROSES CHECK-OUT")
    if not show_today_guests(db, "checkout"): pause(); return
    r = find_reservation(db, ask("Kode booking: "))
    if not r or r["status"] != "sedang_menginap": print("Reservasi aktif tidak ditemukan."); pause(); return
    show_reservation(r)
    try: actual = datetime.strptime(ask("Waktu check-out aktual (YYYY-MM-DD HH:MM): "), "%Y-%m-%d %H:%M")
    except ValueError: print("Format waktu salah."); pause(); return
    scheduled = datetime.combine(parse_date(r["checkout"]), datetime.strptime("12:00", "%H:%M").time())
    late_mins, bill_hrs, rate, fee = calculate_late_checkout_fee(reservation_room_types(r), actual, scheduled)
    print(f"Keterlambatan: {late_mins} menit\nJam yang ditagihkan: {bill_hrs}\nDenda per jam seluruh kamar: {money(rate)}\nTotal denda: {money(fee)}")
    r.update({"late_minutes": late_mins, "late_hours_charged": bill_hrs, "late_fee": fee, "checkout_at": actual.strftime(NOW_FMT), "status": "selesai", "updated_at": stamp()})
    if fee:
        p_code = generate_short_code(p.get("code", p.get("id")) for p in db["payments"])
        db["payments"].append({"id": p_code, "code": p_code, "reservation_code": r["code"], "guest_id": r["guest_id"], "amount": fee, "method": "Tunai (denda checkout)", "status": "berhasil", "created_at": stamp(), "verified_by": admin["username"]})
    log_activity(db, admin["username"], "CHECK_OUT", f"{r['code']} denda {money(fee)}"); save_db(db); print("Check-out berhasil."); pause()

def admin_history(db):
    header("RIWAYAT HOTEL\nRIWAYAT RESERVASI")
    for r in db["reservations"]: print(f"{r['code']} | {r['guest_username']} | Kamar {', '.join(reservation_room_numbers(r))} | {r['status']} | {r['checkin']} - {r['checkout']}")
    print("\nRIWAYAT TRANSAKSI")
    for p in db["payments"]: print(f"{p['id']} | {p['reservation_code']} | {money(p['amount'])} | {p['method']}")
    pause()

def reports(db):
    header("LAPORAN HOTEL")
    f = ask("Filter: 1. Harian  2. Bulanan  3. Tahunan  4. Semua\nPilih filter: ")
    # [MATERI: Dictionary] Pemetaan filter ke prompt input tanggal
    prompts = {"1": "Tanggal (YYYY-MM-DD): ", "2": "Bulan (YYYY-MM): ", "3": "Tahun (YYYY): "}
    if f in prompts:
        period = ask(prompts[f])
        # [DILUAR MODUL] Fungsi anonim (lambda)
        match = lambda s: s.startswith(period)
    else: period, match = "semua", lambda s: True
    reservations = [r for r in db["reservations"] if match(r["created_at"])]
    payments = [p for p in db["payments"] if match(p["created_at"])]
    rooms = db["rooms"]
    count_status = lambda st: sum(1 for r in reservations if r["status"] == st)
    revenue = sum(p["amount"] for p in payments if p["status"] == "berhasil")
    print(f"\nPeriode: {period}\nPendapatan tercatat       : {money(revenue)}\nJumlah seluruh reservasi  : {len(reservations)}\nBooking menunggu DP       : {count_status('menunggu_dp')}\nReservasi aktif/terkonfirmasi: {count_status('terkonfirmasi')+count_status('terkonfirmasi_lunas')}\nTamu sedang menginap      : {count_status('sedang_menginap')}\nReservasi check-out       : {count_status('selesai')}\nReservasi dibatalkan      : {count_status('dibatalkan')}\nKamar aktif               : {sum(1 for r in rooms if r['status'] == 'aktif')}\nKamar maintenance         : {sum(1 for r in rooms if r['status'] == 'maintenance')}\n\nCatatan: statistik kamar menunjukkan kondisi saat laporan dibuat.")
    pause()

def activity_logs(db):
    header("RIWAYAT AKTIVITAS")
    entries = db["activity_logs"][-30:]
    if not entries: print("Belum ada aktivitas yang tercatat.")
    for item in entries:
        print(f"Waktu   : {item.get('time', '-')}\nPengguna: {item.get('actor', '-')}\nAktivitas: {item.get('activity') or readable_action(item.get('action', 'Aktivitas'))}")
        if item.get("detail"): print(f"Keterangan: {item['detail']}")
        print("-" * 56)
    print(f"Menampilkan {len(entries)} aktivitas terakhir (maksimal 30)."); pause()

def main():
    # [MATERI: Try-Except Penanganan Error] Penanganan error global & interupsi keyboard
    try:
        db = load_db()
        while True:
            expire_unpaid(db); header("MENU UTAMA")
            print("1. Informasi hotel\n2. Registrasi tamu\n3. Login\n4. Keluar")
            choice = ask("Pilih menu: ")
            if choice == "1": hotel_info()
            elif choice == "2": register(db)
            elif choice == "3": login(db)
            elif choice == "4": print("Terima kasih telah menggunakan Hotel Nusantara."); break
            else: print("Pilihan tidak tersedia."); pause()
    except (KeyboardInterrupt, EOFError): print("\nProgram dihentikan.")
    except Exception as exc: print(f"\nTerjadi kesalahan: {exc}\nPeriksa file database/hotel_nusantara.json dan coba jalankan ulang.")

# [DILUAR MODUL] Entry point guard (__name__ == "__main__")
if __name__ == "__main__":
    main()

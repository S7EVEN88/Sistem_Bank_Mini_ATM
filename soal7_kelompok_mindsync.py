# =====================================================================
# SISTEM BANK MINI (ATM) - KOPERASI MAHASISWA
# Teknik Pemrograman - Tugas Kelompok - Soal 7
#
# Kelompok : Mindsync
# Anggota  : 1. Steven Chin                        (NPM: 2631140)
#            2. Carly Arya Satya Bahar            (NPM: 2631099)
#            3. Derrick                            (NPM: 2631089)
#            4. Erick Geraldine                    (NPM: 2631078)
#            5. Hau Seng Francesco Patric Sylvester (NPM: 2631162)
# ===================================================================== 

import os
from datetime import datetime

# ---------- pengaturan & aturan bank ----------
# semua angka aturan ditaruh di sini supaya gampang diubah
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bank_data.txt")
ADMIN_PIN = "999999"
WIDTH = 60
MAX_PIN_TRIES = 3

MIN_WITHDRAW = 50000            # minimal tarik sekaligus kelipatannya
MIN_DEPOSIT = 10000
MIN_BALANCE_LEFT = 50000        # saldo yang harus tersisa setelah tarik / transfer
MIN_OPEN_DEPOSIT = 100000
GOLD_OPEN_DEPOSIT = 10000000

SILVER_WITHDRAW_LIMIT = 5000000
GOLD_WITHDRAW_LIMIT = 10000000
SILVER_TRANSFER_FEE = 2500
SILVER_MONTHLY_FEE = 5000
GOLD_MONTHLY_FEE = 10000
SILVER_INTEREST_MIN = 1000000
GOLD_INTEREST_MIN = 10000000

# urutan isi tiap rekening di list accounts
ACC_NO = 0
NAME = 1
PIN = 2
BALANCE = 3
TYPE = 4
BLOCKED = 5
WITHDRAWN = 6

# urutan isi tiap transaksi di list transactions
TRX_NO = 0
TRX_ACC = 1
TRX_TYPE = 2
TRX_AMOUNT = 3
TRX_BALANCE = 4

# ---------- list utama program ----------
accounts = []       # [acc_no, name, pin, balance, account_type, is_blocked, withdrawn_today]
transactions = []   # [trx_no, acc_no, trx_type, amount, balance_after]
activity_log = []   # catatan kejadian selama program jalan (login, blokir, dll)


# ==========================================================
#  FUNCTION TAMPILAN
# ==========================================================

def print_title(title, subtitle=""):
    print()
    print("+" + "=" * (WIDTH - 2) + "+")
    print("|" + title.center(WIDTH - 2) + "|")
    if subtitle != "":
        print("|" + subtitle.center(WIDTH - 2) + "|")
    print("+" + "=" * (WIDTH - 2) + "+")


def print_section(text):
    print()
    print("--[ " + text + " ]" + "-" * (WIDTH - len(text) - 6))


def print_ok(text):
    print("  [OK]    " + text)


def print_fail(text):
    print("  [GAGAL] " + text)


def print_detail(label, value):
    print("    " + label.ljust(20) + ": " + str(value))


def show_menu(title, items, exit_label):
    # items = daftar menu bernomor 1..n, nomor 0 selalu untuk keluar/kembali
    print_section(title)
    for number, label in enumerate(items, start=1):
        print("  [" + str(number) + "]  " + label)
    print("  [0]  " + exit_label)


def format_rupiah(amount):
    text = "Rp" + format(abs(amount), ",").replace(",", ".")
    if amount < 0:
        text = "-" + text
    return text


# ==========================================================
#  FUNCTION INPUT & PENGECEKAN
# ==========================================================

def read_number(prompt, min_value=None, max_value=None):
    # satu-satunya tempat membaca angka, jadi huruf tidak bikin program error.
    # ulang terus sampai user mengetik angka yang benar.
    while True:
        text = input(prompt).strip()
        if not (text.isascii() and text.isdigit()):
            print_fail("Masukkan angka saja (tanpa huruf, titik, koma, atau minus).")
            continue
        if len(text) > 12:
            print_fail("Angka terlalu besar.")
            continue
        number = int(text)
        if min_value is not None and number < min_value:
            print_fail("Angka tidak boleh kurang dari " + str(min_value) + ".")
            continue
        if max_value is not None and number > max_value:
            print_fail("Angka tidak boleh lebih dari " + str(max_value) + ".")
            continue
        return number


def confirm(question):
    while True:
        answer = input("  " + question + " (y/n) : ").strip().lower()
        if answer == "y":
            return True
        elif answer == "n":
            return False
        print_fail("Ketik y atau n saja.")


def is_valid_pin(pin):
    return len(pin) == 6 and pin.isascii() and pin.isdigit()


def find_account(acc_no):
    for account in accounts:
        if account[ACC_NO] == acc_no:
            return account
    return None


def next_account_number():
    if len(accounts) == 0:
        return 1001
    return accounts[-1][ACC_NO] + 1


# ==========================================================
#  FUNCTION ATURAN PERHITUNGAN (Bagian E)
#  kalau ada aturan baru, ubah di function / konstanta ini
# ==========================================================

def get_withdraw_limit(account_type):
    if account_type == "Gold":
        return GOLD_WITHDRAW_LIMIT
    else:
        return SILVER_WITHDRAW_LIMIT


def calculate_transfer_fee(account_type):
    if account_type == "Gold":
        return 0
    else:
        return SILVER_TRANSFER_FEE


def get_monthly_fee(account_type):
    if account_type == "Gold":
        return GOLD_MONTHLY_FEE
    else:
        return SILVER_MONTHLY_FEE


def calculate_interest(account_type, balance):
    # 0,5% = 5 per mil, 1% = 10 per mil. Pakai // supaya dibulatkan ke bawah
    if account_type == "Gold":
        if balance >= GOLD_INTEREST_MIN:
            return balance * 10 // 1000
        return balance * 5 // 1000
    else:
        if balance >= SILVER_INTEREST_MIN:
            return balance * 5 // 1000
        return 0


def check_withdraw(account, amount):
    # urutan cek: minimal, kelipatan, sisa saldo, batas harian.
    # return pesan alasan kalau ditolak, return None kalau lolos semua.
    if amount < MIN_WITHDRAW:
        return "Minimal tarik tunai " + format_rupiah(MIN_WITHDRAW) + "."
    if amount % MIN_WITHDRAW != 0:
        return "Jumlah harus kelipatan " + format_rupiah(MIN_WITHDRAW) + "."
    if account[BALANCE] - amount < MIN_BALANCE_LEFT:
        return "Saldo tersisa minimal " + format_rupiah(MIN_BALANCE_LEFT) + "."
    limit = get_withdraw_limit(account[TYPE])
    if account[WITHDRAWN] + amount > limit:
        left = limit - account[WITHDRAWN]
        return ("Melebihi batas tarik harian " + format_rupiah(limit)
                + " (sisa batas hari ini " + format_rupiah(left) + ").")
    return None


# ==========================================================
#  FUNCTION DATA, TRANSAKSI, LOG, DAN FILE
# ==========================================================

def add_transaction(acc_no, trx_type, amount, balance_after):
    trx_no = len(transactions) + 1
    transactions.append([trx_no, acc_no, trx_type, amount, balance_after])


def log_activity(text):
    activity_log.append(datetime.now().strftime("%H:%M:%S") + "  " + text)


def load_default_data():
    accounts.clear()
    transactions.clear()
    accounts.append([1001, "Andi", "123456", 2500000, "Silver", False, 0])
    accounts.append([1002, "Siti", "654321", 15000000, "Gold", False, 0])
    accounts.append([1003, "Budi", "111222", 300000, "Silver", False, 0])


def save_data():
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            file.write("[ACCOUNTS]\n")
            for acc in accounts:
                row = [acc[ACC_NO], acc[NAME], acc[PIN], acc[BALANCE],
                       acc[TYPE], int(acc[BLOCKED]), acc[WITHDRAWN]]
                file.write("|".join(str(item) for item in row) + "\n")
            file.write("[TRANSACTIONS]\n")
            for trx in transactions:
                file.write("|".join(str(item) for item in trx) + "\n")
    except OSError:
        print_fail("Data gagal disimpan ke file.")


def load_data():
    # return True kalau data diambil dari file, False kalau pakai data awal
    if not os.path.exists(DATA_FILE):
        load_default_data()
        return False

    new_accounts = []
    new_transactions = []
    section = ""
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            for line in file:
                line = line.strip()
                if line == "":
                    continue
                if line.startswith("["):
                    section = line
                    continue
                parts = line.split("|")
                if section == "[ACCOUNTS]":
                    new_accounts.append([int(parts[0]), parts[1], parts[2], int(parts[3]),
                                         parts[4], parts[5] == "1", int(parts[6])])
                elif section == "[TRANSACTIONS]":
                    new_transactions.append([int(parts[0]), int(parts[1]), parts[2],
                                             int(parts[3]), int(parts[4])])
    except (OSError, ValueError, IndexError):
        new_accounts = []

    if len(new_accounts) == 0:
        print_fail("File data rusak atau kosong, program memakai data awal.")
        load_default_data()
        return False

    accounts[:] = new_accounts
    transactions[:] = new_transactions
    return True


# ==========================================================
#  LOGIN & BUKA REKENING
# ==========================================================

def login():
    # return rekening kalau berhasil login, None kalau gagal / batal
    print_section("LOGIN NASABAH")
    acc_no = read_number("  No rekening (0 = batal) : ", 0)
    if acc_no == 0:
        return None

    account = find_account(acc_no)
    if account is None:
        print_fail("Rekening tidak ditemukan.")
        return None
    if account[BLOCKED]:
        print_fail("Rekening diblokir. Hubungi admin untuk membuka blokir.")
        return None

    wrong_count = 0
    while wrong_count < MAX_PIN_TRIES:
        pin = input("  PIN                     : ").strip()
        if pin == account[PIN]:
            print_ok("Login berhasil. Selamat datang, " + account[NAME] + ".")
            log_activity("Login berhasil: " + str(acc_no) + " " + account[NAME])
            return account
        wrong_count += 1
        left = MAX_PIN_TRIES - wrong_count
        if left > 0:
            print_fail("PIN salah. Sisa percobaan: " + str(left))

    # keluar dari while berarti sudah 3 kali berturut-turut salah
    account[BLOCKED] = True
    print_fail("PIN salah " + str(MAX_PIN_TRIES) + " kali. Rekening " + str(acc_no) + " DIBLOKIR.")
    log_activity("Rekening " + str(acc_no) + " " + account[NAME] + " diblokir (PIN salah 3x)")
    return None


def open_account():
    print_title("BUKA REKENING BARU")
    print("  Setoran awal minimal " + format_rupiah(MIN_OPEN_DEPOSIT) + ".")
    print("  Setoran awal " + format_rupiah(GOLD_OPEN_DEPOSIT) + " ke atas otomatis jadi rekening Gold.")
    print()

    name = ""
    while name == "":
        name = input("  Nama (ketik 'batal' untuk keluar) : ").strip()
        if name == "":
            print_fail("Nama tidak boleh kosong.")
    if name.lower() == "batal":
        print("  Dibatalkan.")
        return
    name = name.replace("|", " ")      # tanda | dipakai sebagai pemisah di file data

    while True:
        pin = input("  PIN (6 digit angka)               : ").strip()
        if is_valid_pin(pin):
            break
        print_fail("PIN harus tepat 6 digit angka.")

    while True:
        deposit = read_number("  Setoran awal (0 = batal)          : ", 0)
        if deposit == 0:
            print("  Dibatalkan.")
            return
        if deposit < MIN_OPEN_DEPOSIT:
            print_fail("Setoran awal minimal " + format_rupiah(MIN_OPEN_DEPOSIT) + ".")
            continue
        break

    if deposit >= GOLD_OPEN_DEPOSIT:
        account_type = "Gold"
    else:
        account_type = "Silver"

    acc_no = next_account_number()
    accounts.append([acc_no, name, pin, deposit, account_type, False, 0])
    add_transaction(acc_no, "SETOR", deposit, deposit)
    log_activity("Rekening baru " + str(acc_no) + " " + name + " (" + account_type + ")")

    print_ok("Rekening berhasil dibuat.")
    print_detail("No rekening", acc_no)
    print_detail("Nama", name)
    print_detail("Jenis", account_type)
    print_detail("Saldo awal", format_rupiah(deposit))


# ==========================================================
#  MENU NASABAH
# ==========================================================

def customer_menu(account):
    while True:
        show_menu("MENU NASABAH - " + account[NAME] + " (" + str(account[ACC_NO]) + ")",
                  ["Cek saldo", "Tarik tunai", "Setor", "Transfer", "Mutasi", "Ganti PIN"],
                  "Logout")
        choice = read_number("  Pilih menu : ", 0, 6)

        if choice == 1:
            check_balance(account)
        elif choice == 2:
            withdraw(account)
        elif choice == 3:
            deposit(account)
        elif choice == 4:
            transfer(account)
        elif choice == 5:
            show_mutation(account)
        elif choice == 6:
            change_pin(account)
        elif choice == 0:
            print_ok("Logout berhasil. Sampai jumpa, " + account[NAME] + ".")
            log_activity("Logout: " + str(account[ACC_NO]) + " " + account[NAME])
            break
        else:
            print_fail("Menu tidak tersedia.")

        save_data()     # simpan setiap habis satu proses


def check_balance(account):
    print_section("CEK SALDO")
    left_today = get_withdraw_limit(account[TYPE]) - account[WITHDRAWN]
    print_detail("No rekening", account[ACC_NO])
    print_detail("Nama", account[NAME])
    print_detail("Jenis", account[TYPE])
    print_detail("Saldo", format_rupiah(account[BALANCE]))
    print_detail("Sisa batas tarik", format_rupiah(left_today))


def withdraw(account):
    print_section("TARIK TUNAI")
    limit = get_withdraw_limit(account[TYPE])
    print_detail("Saldo", format_rupiah(account[BALANCE]))
    print_detail("Sisa batas hari ini", format_rupiah(limit - account[WITHDRAWN]))

    amount = read_number("  Jumlah tarik (0 = batal) : ", 0)
    if amount == 0:
        print("  Dibatalkan.")
        return

    error = check_withdraw(account, amount)
    if error is not None:
        print_fail(error)
        return

    account[BALANCE] -= amount
    account[WITHDRAWN] += amount
    add_transaction(account[ACC_NO], "TARIK", amount, account[BALANCE])
    print_ok("Tarik tunai berhasil.")
    print_detail("Jumlah", format_rupiah(amount))
    print_detail("Saldo", format_rupiah(account[BALANCE]))


def deposit(account):
    print_section("SETOR TUNAI")
    amount = read_number("  Jumlah setor (0 = batal) : ", 0)
    if amount == 0:
        print("  Dibatalkan.")
        return
    if amount < MIN_DEPOSIT:
        print_fail("Minimal setor " + format_rupiah(MIN_DEPOSIT) + ".")
        return

    account[BALANCE] += amount
    add_transaction(account[ACC_NO], "SETOR", amount, account[BALANCE])
    print_ok("Setor tunai berhasil.")
    print_detail("Jumlah", format_rupiah(amount))
    print_detail("Saldo", format_rupiah(account[BALANCE]))


def transfer(account):
    print_section("TRANSFER")
    fee = calculate_transfer_fee(account[TYPE])
    print_detail("Saldo", format_rupiah(account[BALANCE]))
    if fee > 0:
        print_detail("Biaya admin", format_rupiah(fee))
    else:
        print_detail("Biaya admin", "Gratis")

    target_no = read_number("  No rekening tujuan (0 = batal) : ", 0)
    if target_no == 0:
        print("  Dibatalkan.")
        return
    if target_no == account[ACC_NO]:
        print_fail("Tidak bisa transfer ke rekening sendiri.")
        return
    target = find_account(target_no)
    if target is None:
        print_fail("Rekening tujuan tidak ditemukan.")
        return
    print_detail("Penerima", target[NAME])

    amount = read_number("  Jumlah transfer (0 = batal)    : ", 0)
    if amount == 0:
        print("  Dibatalkan.")
        return
    if account[BALANCE] - amount - fee < MIN_BALANCE_LEFT:
        print_fail("Saldo tersisa setelah transfer + biaya admin minimal "
                   + format_rupiah(MIN_BALANCE_LEFT) + ".")
        return

    account[BALANCE] -= amount
    target[BALANCE] += amount
    add_transaction(account[ACC_NO], "TRANSFER KELUAR", amount, account[BALANCE])
    add_transaction(target[ACC_NO], "TRANSFER MASUK", amount, target[BALANCE])
    if fee > 0:
        account[BALANCE] -= fee
        add_transaction(account[ACC_NO], "ADMIN", fee, account[BALANCE])

    print_ok("Transfer berhasil.")
    print_detail("Tujuan", str(target[ACC_NO]) + " (" + target[NAME] + ")")
    print_detail("Jumlah", format_rupiah(amount))
    print_detail("Biaya admin", format_rupiah(fee))
    print_detail("Saldo", format_rupiah(account[BALANCE]))


def show_mutation(account):
    print_section("MUTASI " + str(account[ACC_NO]) + " - 5 TRANSAKSI TERAKHIR")
    count = 0
    print(f"  {'No':<5}{'Jenis':<17}{'Jumlah':>14}{'Saldo':>16}")
    # dibaca dari belakang supaya yang terbaru muncul paling atas
    for trx in reversed(transactions):
        if trx[TRX_ACC] != account[ACC_NO]:
            continue
        print(f"  {trx[TRX_NO]:<5}{trx[TRX_TYPE]:<17}"
              f"{format_rupiah(trx[TRX_AMOUNT]):>14}{format_rupiah(trx[TRX_BALANCE]):>16}")
        count += 1
        if count == 5:
            break
    if count == 0:
        print("  Belum ada transaksi.")


def change_pin(account):
    print_section("GANTI PIN")
    old_pin = input("  PIN lama                : ").strip()
    if old_pin != account[PIN]:
        print_fail("PIN lama salah.")
        return

    new_pin = input("  PIN baru (6 digit)      : ").strip()
    if not is_valid_pin(new_pin):
        print_fail("PIN baru harus tepat 6 digit angka.")
        return
    again = input("  Ulangi PIN baru         : ").strip()
    if new_pin != again:
        print_fail("PIN baru yang diketik dua kali tidak sama.")
        return

    account[PIN] = new_pin
    log_activity("PIN diganti: " + str(account[ACC_NO]) + " " + account[NAME])
    print_ok("PIN berhasil diganti.")


# ==========================================================
#  MENU ADMIN
# ==========================================================

def admin_menu():
    print_title("MENU ADMIN")
    pin = input("  PIN admin : ").strip()
    if pin != ADMIN_PIN:
        print_fail("PIN admin salah.")
        return

    while True:
        show_menu("MENU ADMIN",
                  ["Proses akhir bulan", "Buka blokir rekening", "Rekap bank",
                   "Log aktivitas", "Reset data ke awal"],
                  "Kembali")
        choice = read_number("  Pilih menu : ", 0, 5)

        if choice == 1:
            process_month_end()
        elif choice == 2:
            unblock_account()
        elif choice == 3:
            show_recap()
        elif choice == 4:
            show_activity_log()
        elif choice == 5:
            reset_data()
        elif choice == 0:
            break
        else:
            print_fail("Menu tidak tersedia.")

        save_data()


def process_month_end():
    print_section("PROSES AKHIR BULAN")
    if len(accounts) == 0:
        print_fail("Belum ada rekening yang bisa diproses.")
        return
    if not confirm("Proses bunga dan biaya admin untuk semua rekening?"):
        print("  Dibatalkan.")
        return

    print()
    print(f"  {'No':<6}{'Nama':<9}{'Jenis':<8}{'Bunga':>10}{'Admin':>10}{'Saldo':>14}")
    for account in accounts:
        # 1) bunga dulu, 2) baru potong biaya admin bulanan
        interest = calculate_interest(account[TYPE], account[BALANCE])
        if interest > 0:
            account[BALANCE] += interest
            add_transaction(account[ACC_NO], "BUNGA", interest, account[BALANCE])

        fee = get_monthly_fee(account[TYPE])
        if fee > account[BALANCE]:
            fee = account[BALANCE]          # saldo tidak boleh minus
        if fee > 0:
            account[BALANCE] -= fee
            add_transaction(account[ACC_NO], "ADMIN", fee, account[BALANCE])

        account[WITHDRAWN] = 0              # anggap ganti bulan = batas tarik harian ikut direset
        print(f"  {account[ACC_NO]:<6}{account[NAME]:<9.9}{account[TYPE]:<8}"
              f"{format_rupiah(interest):>10}{format_rupiah(-fee):>10}"
              f"{format_rupiah(account[BALANCE]):>14}")

    log_activity("Proses akhir bulan dijalankan")
    print_ok("Proses akhir bulan selesai.")


def unblock_account():
    print_section("BUKA BLOKIR REKENING")
    blocked_count = 0
    for account in accounts:
        if account[BLOCKED]:
            print("  " + str(account[ACC_NO]) + "  " + account[NAME])
            blocked_count += 1
    if blocked_count == 0:
        print("  Tidak ada rekening yang sedang diblokir.")
        return

    acc_no = read_number("  No rekening yang dibuka (0 = batal) : ", 0)
    if acc_no == 0:
        print("  Dibatalkan.")
        return
    account = find_account(acc_no)
    if account is None:
        print_fail("Rekening tidak ditemukan.")
    elif not account[BLOCKED]:
        print_fail("Rekening ini tidak sedang diblokir.")
    else:
        account[BLOCKED] = False
        log_activity("Blokir rekening " + str(acc_no) + " " + account[NAME] + " dibuka admin")
        print_ok("Blokir rekening " + str(acc_no) + " (" + account[NAME] + ") sudah dibuka.")


def show_recap():
    print_section("REKAP BANK")
    if len(accounts) == 0:
        print("  Belum ada data rekening, rekap belum bisa dibuat.")
        return

    # tabel rekening + hitung total dan saldo terbesar sekalian
    print(f"  {'No Rek':<8}{'Nama':<14}{'Jenis':<8}{'Saldo':>16}  Status")
    total = 0
    biggest = accounts[0]
    for account in accounts:
        if account[BLOCKED]:
            status = "Blokir"
        else:
            status = "Aktif"
        print(f"  {account[ACC_NO]:<8}{account[NAME]:<14.14}{account[TYPE]:<8}"
              f"{format_rupiah(account[BALANCE]):>16}  {status}")
        total += account[BALANCE]
        if account[BALANCE] > biggest[BALANCE]:
            biggest = account
    print("  " + "-" * 54)
    print("  Total saldo bank   : " + format_rupiah(total))

    # jumlah transaksi per jenis. Transfer dihitung per kejadian (sisi KELUAR saja)
    count_withdraw = 0
    count_deposit = 0
    count_transfer = 0
    for trx in transactions:
        if trx[TRX_TYPE] == "TARIK":
            count_withdraw += 1
        elif trx[TRX_TYPE] == "SETOR":
            count_deposit += 1
        elif trx[TRX_TYPE] == "TRANSFER KELUAR":
            count_transfer += 1
    print()
    print("  Jumlah transaksi")
    if len(transactions) == 0:
        print("    Belum ada transaksi.")
    else:
        print("    Tarik            : " + str(count_withdraw))
        print("    Setor            : " + str(count_deposit))
        print("    Transfer         : " + str(count_transfer))

    print()
    print("  Saldo terbesar     : " + biggest[NAME] + " (" + format_rupiah(biggest[BALANCE]) + ")")


def show_activity_log():
    print_section("LOG AKTIVITAS (SESI INI)")
    if len(activity_log) == 0:
        print("  Belum ada aktivitas.")
        return
    for number, line in enumerate(activity_log, start=1):
        print("  " + str(number).rjust(2) + ". " + line)


def reset_data():
    print_section("RESET DATA")
    print("  Semua rekening dan transaksi akan dikembalikan ke data awal.")
    if not confirm("Yakin mau reset?"):
        print("  Dibatalkan.")
        return
    load_default_data()
    save_data()
    log_activity("Data direset ke kondisi awal")
    print_ok("Data sudah dikembalikan ke data awal.")


# ==========================================================
#  PROGRAM UTAMA
# ==========================================================

def main():
    loaded = load_data()
    print_title("KOPERASI MAHASISWA", "MINI BANK - LAYANAN ATM")
    if loaded:
        print("  Data dimuat dari bank_data.txt")
    else:
        print("  Memakai data awal (belum ada bank_data.txt)")

    try:
        while True:
            show_menu("MENU UTAMA",
                      ["Login nasabah", "Buka rekening baru", "Menu admin"],
                      "Keluar")
            choice = read_number("  Pilih menu : ", 0, 3)

            if choice == 1:
                account = login()
                if account is not None:
                    customer_menu(account)
                save_data()         # status blokir bisa berubah waktu login
            elif choice == 2:
                open_account()
                save_data()
            elif choice == 3:
                admin_menu()
            elif choice == 0:
                break
            else:
                print_fail("Menu tidak tersedia.")
    except (KeyboardInterrupt, EOFError):
        print()

    save_data()
    print_title("Terima kasih sudah memakai Mini Bank")


main()

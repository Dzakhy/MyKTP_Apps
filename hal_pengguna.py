from flet import *
# Mengimpor fungsi halaman dari file lain
from form.form_beranda import form_beranda  
from form.form_profil import form_profil
from form.form_kelola_penduduk import form_kelola_penduduk
from form.form_kelola_informasi import form_kelola_informasi

from session_manager import get_session, clear_session  # Mengimpor dari session_manager

def main_hal_pengguna(page: Page):
    # Mendapatkan sesi pengguna
    user, hak_akses = get_session()
    page.title = f"Aplikasi Pendaftaran KTP Digital - Halaman Pengguna ({user} - {hak_akses})"
    page.window_width = "auto"  # Menentukan lebar jendela aplikasi

    # Inisialisasi indeks halaman yang dipilih
    selected_index = 0
    pages = [
    lambda: form_beranda(page), 
    lambda: form_kelola_penduduk(page),
    lambda: form_kelola_informasi(page),
    lambda: form_profil(page)
    ]

    # Fungsi untuk menangani perubahan navigasi
    def on_navigation_change(e):
        nonlocal selected_index
        selected_index = e.control.selected_index
        # Perbarui halaman yang ditampilkan
        content_area.controls.clear()  # Hapus konten yang ada
        content_area.controls.append(pages[selected_index]())  # Tambahkan halaman baru
        page.update()

    # Membuat NavigationRail untuk navigasi
    rail = NavigationRail(
        selected_index = selected_index,  # Indeks halaman yang dipilih
        label_type = NavigationRailLabelType.ALL,  # Tampilkan label untuk semua destinasi
        destinations = [
            NavigationRailDestination(
                icon = icons.HOME,
                selected_icon = icons.HOME,
                label = "Beranda"
            ),
            NavigationRailDestination(
                icon = icons.PEOPLE,
                selected_icon = icons.PEOPLE,
                label = "Kelola Penduduk"
            ),
            NavigationRailDestination(
                icon = icons.LOCAL_POST_OFFICE,
                selected_icon = icons.LOCAL_POST_OFFICE,
                label = "Informasi"
            ),
            NavigationRailDestination(
                icon = icons.PERSON,
                selected_icon = icons.PERSON,
                label = "Profil"
            ),           
        ],
        height = 500,  # Menentukan tinggi dari NavigationRail
        on_change = on_navigation_change,  # Fungsi untuk menangani perubahan pada navigasi
    )

    # Membuat area konten untuk menampung halaman
    content_area = Column()
    content_area.controls.append(pages[selected_index]())  # Menampilkan halaman awal

    # Menambahkan NavigationRail dan area konten ke halaman utama
    page.add(
        Row(
            [
                Column([  # Kolom untuk NavigationRail dan tombol Keluar
                    rail, 
                     # Ikon dan nama pengguna
                    Container(
                        Column(
                            [
                                Icon(icons.ACCOUNT_CIRCLE, size = 50, color = colors.BLUE_500),
                                Text(user, size = 14, weight="bold", text_align = "center"),
                                Text(f"Hak Akses: {hak_akses}", size = 12, color=colors.GREY),
                            ],
                            alignment="center",  # Menyusun isi kolom ke tengah secara vertikal dan horizontal
                            horizontal_alignment="center",  # Menyusun isi kolom secara horizontal di tengah
                        ),
                        padding = padding.symmetric(vertical = 20),
                        alignment = alignment.center,
                        width = 200,
                    ),
                    Container(  # Membungkus ElevatedButton dalam Container untuk menata posisinya
                        ElevatedButton(
                            "Keluar", 
                            color = 'white',  # Warna teks tombol
                            width = 100,  # Lebar tombol
                            bgcolor = 'blue',  # Warna latar belakang tombol
                            on_click = lambda e: handle_logout(page)  # Menangani klik tombol Keluar
                        ),
                        alignment = alignment.center,  # Menyusun tombol di tengah
                        width = 200,  # Menetapkan lebar Container agar sesuai dengan ukuran tombol
                    ),
                ], alignment = alignment.center, width = 200),  # Penyusunan vertikal dari rail dan tombol
                VerticalDivider(width = 1),  # Membuat pemisah vertikal
                content_area,  # Menampilkan area konten
            ],
            expand = True,  # Membuat layout mengisi seluruh ruang
        ),
        
    )

# Fungsi untuk menangani proses logout
def handle_logout(page: Page):
    # Dialog konfirmasi
    def on_confirm(e):
        clear_session()  # Menghapus sesi pengguna
        page.window_close()  # Menutup jendela aplikasi saat ini
        # import subprocess
        # subprocess.Popen(["python", "hal_login.py"])  # Membuka halaman login menggunakan subprocess

    def on_cancel(e):
        page.dialog.open = False
        page.update()

    konfirmasi_dialog = AlertDialog(
        title = Row([
            Icon(icons.WARNING_ROUNDED, color = colors.RED, size = 30),  # Ikon peringatan
            Text("Konfirmasi Keluar", size = 20, weight = "bold", color = colors.BLACK),  # Judul dengan teks
        ],
        spacing = 10,  # Jarak antara ikon dan teks
        alignment = "start",  # Menyusun ke kiri
    ),
        content = Text("Apakah Anda yakin ingin keluar?"),
        actions = [
            TextButton("Batal", on_click = on_cancel),
            TextButton("Keluar", on_click = on_confirm),
        ],
        actions_alignment = "end",
    )
    
    # Membuka dialog konfirmasi
    page.dialog = konfirmasi_dialog
    konfirmasi_dialog.open = True
    page.update()
    
# Menjalankan aplikasi
# app(target = main_hal_pengguna)

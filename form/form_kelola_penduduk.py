from flet import *
import mysql.connector
from datetime import datetime, timedelta

# Fungsi untuk membuat koneksi baru ke database
def renew_koneksi_db():
    try:
        # Tutup koneksi sebelumnya jika ada
        global koneksi_db, cursor
        if 'koneksi_db' in globals() and koneksi_db.is_connected():
            cursor.close()
            koneksi_db.close()
            print("Koneksi database lama ditutup.")

        # Membuat koneksi baru
        koneksi_db = mysql.connector.connect(
            host = "localhost",
            user = "root",
            password = "",
            # port="4306",
            database = "mad_uas_202153143"
        )
        cursor = koneksi_db.cursor()
        print("Koneksi database berhasil diperbarui!")
    except mysql.connector.Error as err:
        print(f"Terjadi kesalahan koneksi database: {err}")

# Fungsi untuk mengambil data penduduk dari database MySQL
def ambil_data_penduduk():
    # Query untuk mengambil data penduduk
    query = "SELECT * FROM penduduk ORDER BY id_penduduk DESC"
    cursor.execute(query)

    # Mengambil semua baris data
    data_penduduk = cursor.fetchall()

    return data_penduduk

# Halaman kelola penduduk
def form_kelola_penduduk(page : Page):
    # Memanggil fungsi untuk memperbarui koneksi database
    renew_koneksi_db()

    # Mengambil data penduduk dari database MySQL
    data_penduduk = ambil_data_penduduk()

    # Variabel untuk paginasi
    baris_data_per_hal = 5  # Jumlah baris per halaman
    hal_sekarang = 0  # Mulai dari halaman pertama

    # Membuat inputan untuk form entri
    inputan_pencarian = TextField(label = "Cari by Nama penduduk", width = 300, autofocus = True) # Membuat TextField untuk pencarian
    inputan_id_penduduk = TextField(visible = False, width = 300)  # Field ID yang disembunyikan
    inputan_nik = TextField(label = "NIK", width = 300)
    inputan_nama = TextField(label = "Nama penduduk", width = 300)
    inputan_jenis_kelamin = Dropdown(label = "Jenis Kelamin", width = 300, options = [dropdown.Option("Laki-laki"), dropdown.Option("Perempuan")])
    inputan_tanggal_lahir = TextField(label = "Tanggal lahir", width = 300)

    def ubah_tanggal_lahir(e):
        tanggal = opsi_tanggal_lahir.value
        inputan_tanggal_lahir.value = tanggal.strftime("%Y-%m-%d")
        inputan_tanggal_lahir.update()
        
    def opsi_tanggal_lahir_dismissed(e):
        tanggal = opsi_tanggal_lahir.value
        inputan_tanggal_lahir.value = tanggal.strftime("%Y-%m-%d")
        inputan_tanggal_lahir.update()

    opsi_tanggal_lahir = DatePicker(
        on_change=ubah_tanggal_lahir,
        on_dismiss=opsi_tanggal_lahir_dismissed,
        first_date=datetime(1990, 1, 1),
        last_date=datetime.today()
    )

    inputan_alamat = TextField(label = "Alamat", width = 300)
    snack_bar_berhasil = SnackBar( Text("Operasi berhasil"), bgcolor = "blue")
    snack_bar_gagal = SnackBar( Text("Operasi gagal"), bgcolor = "red")

    # Fungsi untuk membersihkan form entri
    def bersihkan_form_entri(e = None):
        inputan_id_penduduk.value = ""
        inputan_nik.value = ""
        inputan_nama.value = ""
        inputan_jenis_kelamin.value = ""
        inputan_tanggal_lahir.value = ""
        inputan_alamat.value = ""
        
        inputan_id_penduduk.update()
        inputan_nik.update()
        inputan_nama.update()
        inputan_jenis_kelamin.update()
        inputan_tanggal_lahir.update()
        inputan_alamat.update()

    # Fungsi untuk mengisi data penduduk ke dalam form entri (edit data)
    def detail_data_penduduk(e):
        inputan_id_penduduk.value = e.control.data[0]
        inputan_nik.value = e.control.data[1]
        inputan_nama.value = e.control.data[2]
        inputan_jenis_kelamin.value = e.control.data[3]
        inputan_tanggal_lahir.value = e.control.data[4]
        inputan_alamat.value = e.control.data[5]
        
        inputan_id_penduduk.update()
        inputan_nik.update()
        inputan_nama.update()
        inputan_jenis_kelamin.update()
        inputan_tanggal_lahir.update()
        inputan_alamat.update()

    # Fungsi untuk menyimpan data penduduk ke database
    def simpan_data_penduduk(e):
        try:
            if (inputan_id_penduduk.value == '') :
                sql = "INSERT INTO penduduk (id_penduduk, nik, nama, jenis_kelamin, tanggal_lahir, alamat) VALUES(%s, %s, %s, %s, %s, %s)"
                val = ('', inputan_nik.value, inputan_nama.value, inputan_jenis_kelamin.value, inputan_tanggal_lahir.value, inputan_alamat.value)
            else :
                sql = "UPDATE penduduk SET nik = %s, nama = %s, jenis_kelamin = %s, tanggal_lahir = %s, alamat = %s WHERE id_penduduk = %s"
                val = (inputan_nik.value, inputan_nama.value, inputan_jenis_kelamin.value, inputan_tanggal_lahir.value, inputan_alamat.value, inputan_id_penduduk.value)
            
            cursor.execute(sql, val)
            koneksi_db.commit()
            print(cursor.rowcount, "Data di simpan!")
            
            data_penduduk = ambil_data_penduduk()  # Mengambil kembali data penduduk yang terbaru dari database
            # Reset data yang telah difilter menjadi data terbaru
            nonlocal filtered_data_penduduk
            filtered_data_penduduk = data_penduduk  # Set data yang difilter menjadi data terbaru

            # Memperbarui baris data penduduk di tabel berdasarkan data yang sudah difilter
            update_baris_data_penduduk()
            bersihkan_form_entri()

            # Menampilkan snack bar sukses
            snack_bar_berhasil.open = True
            snack_bar_berhasil.update()

        except Exception as e:
            print(e)
            print("Ada yang error!")

    # Fungsi untuk menghapus data penduduk
    def hapus_data_penduduk(e):
        try:
            sql = "DELETE FROM penduduk WHERE id_penduduk = %s"
            val = (e.control.data,)
            cursor.execute(sql, val)
            koneksi_db.commit()
            print(cursor.rowcount, "Data di hapus!")

            # Setelah data dihapus, ambil kembali data penduduk dan update tabel
            data_penduduk = ambil_data_penduduk()  # Mengambil kembali data penduduk yang terbaru dari database

            # Reset data yang telah difilter menjadi data terbaru
            nonlocal filtered_data_penduduk
            filtered_data_penduduk = data_penduduk  # Set data yang difilter menjadi data terbaru

            # Memperbarui baris data penduduk di tabel berdasarkan data yang sudah difilter
            update_baris_data_penduduk()

            # Menampilkan snack bar sukses
            snack_bar_berhasil.open = True
            snack_bar_berhasil.update()
            bersihkan_form_entri()
            
        except Exception as e:
            print(e)
            print("Ada yang error!")

    # Variabel untuk menyimpan data penduduk yang telah difilter
    filtered_data_penduduk = data_penduduk

    # Fungsi untuk memfilter data penduduk berdasarkan input di search field
    def filter_penduduk(e):
        data_penduduk = ambil_data_penduduk()  # Mengambil kembali data penduduk yang terbaru dari database
        query_pencarian = inputan_pencarian.value.lower()  # Mendapatkan kata pencarian dalam huruf kecil
        nonlocal filtered_data_penduduk
        # Memfilter data penduduk berdasarkan pendudukname (tidak peka huruf besar/kecil)
        filtered_data_penduduk = [penduduk_kolom for penduduk_kolom in data_penduduk if query_pencarian in penduduk_kolom[2].lower()]
        update_baris_data_penduduk()  # Memperbarui DataTable setelah difilter

    # Menghubungkan fungsi filter dengan perubahan nilai di search field
    inputan_pencarian.on_change = filter_penduduk

    # Fungsi untuk membuat DataRow berdasarkan data penduduk yang sudah difilter
    def update_baris_data_penduduk():
        nonlocal baris_data_penduduk
        # Menghitung indeks mulai dan akhir berdasarkan halaman saat ini
        index_mulai = hal_sekarang * baris_data_per_hal
        index_selesai = index_mulai + baris_data_per_hal
        hal_data = filtered_data_penduduk[index_mulai:index_selesai]  # Mendapatkan data sesuai dengan halaman yang aktif
        
        baris_data_penduduk = [
            DataRow(
                cells=[
                    DataCell(Text(str(index_mulai + i + 1))),  # Nomor urut otomatis (indeks mulai dari 1)
                    DataCell(Text(penduduk_kolom[1])),  # nik
                    DataCell(Text(penduduk_kolom[2])),  # nama penduduk
                    DataCell(Text(penduduk_kolom[3])),  # nama jenis kelamin
                    DataCell(Text(penduduk_kolom[4])),  # nama tanggal
                    DataCell(Text(penduduk_kolom[5])),  # nama alamat
                    DataCell(
                        Row([
                            IconButton("create", icon_color = "grey", data = penduduk_kolom, on_click = detail_data_penduduk),
                            IconButton("delete", icon_color = "red", data = penduduk_kolom[0], on_click = hapus_data_penduduk),
                        ])
                    ),
                ]
            )
            for i, penduduk_kolom in enumerate(hal_data)
        ]
        
        # Memperbarui DataTable dengan baris yang sudah difilter
        tabel_data_penduduk.rows = baris_data_penduduk
        tabel_data_penduduk.update()  # Menyegarkan DataTable untuk menampilkan baris yang sudah diperbarui

    # Inisialisasi pembuatan DataRow berdasarkan data penduduk yang sudah difilter
    baris_data_penduduk = [
        DataRow(
            cells = [
                DataCell(Text(str(i + 1))),  # Nomor urut otomatis (indeks mulai dari 1)
                DataCell(Text(penduduk_kolom[1])),  # nik
                DataCell(Text(penduduk_kolom[2])),  # nama penduduk
                DataCell(Text(penduduk_kolom[3])),  # nama penduduk
                DataCell(Text(penduduk_kolom[4])),  # nama penduduk
                DataCell(Text(penduduk_kolom[5])),  # nama penduduk
                DataCell(
                    Row([
                        IconButton("create", icon_color = "grey", data = penduduk_kolom, on_click = detail_data_penduduk),
                        IconButton("delete", icon_color = "red", data = penduduk_kolom[0], on_click = hapus_data_penduduk),
                    ])
                ),
            ]
        )
        for i, penduduk_kolom in enumerate(filtered_data_penduduk[:baris_data_per_hal])
    ]
    
    # Membuat DataTable dan menyimpannya dalam variabel
    tabel_data_penduduk = DataTable(
        columns = [
            DataColumn(Text("No.")),
            DataColumn(Text("NIK")),
            DataColumn(Text("Nama Lengkap")),
            DataColumn(Text("Jenis Kelamin")),
            DataColumn(Text("Tanggal Lahir")),
            DataColumn(Text("Alamat")),
            DataColumn(Text("Opsi")),
        ],
        rows = baris_data_penduduk,  # Menggunakan baris yang dibuat secara dinamis berdasarkan data yang sudah difilter
        width = "auto",  # Menyesuaikan lebar secara otomatis berdasarkan konten
    )

    # Kontrol untuk tombol navigasi pagination
    def pergi_hal_sebelumnya(e):
        nonlocal hal_sekarang
        if hal_sekarang > 0:
            hal_sekarang -= 1
            update_baris_data_penduduk()  # Memperbarui tabel dengan data halaman baru

    def pergi_hal_selanjutnya(e):
        nonlocal hal_sekarang
        if (hal_sekarang + 1) * baris_data_per_hal < len(filtered_data_penduduk):
            hal_sekarang += 1
            update_baris_data_penduduk()  # Memperbarui tabel dengan data halaman baru

    btn_sebelumnya = ElevatedButton("Sebelumnya", bgcolor=colors.BLUE_500, color=colors.WHITE, on_click = pergi_hal_sebelumnya)
    btn_selanjutnya = ElevatedButton("Berikutnya", bgcolor=colors.BLUE_500, color=colors.WHITE, on_click = pergi_hal_selanjutnya)

    # Membuat bagian kiri dengan form
    form_kiri = Container(
        Column(
            controls = [
                Text("Form Entri", size = 14, weight = FontWeight.BOLD),
                inputan_id_penduduk,
                Text("Masukkan NIK :"),
                inputan_nik,
                Text("Masukkan Nama Lengkap:"),
                inputan_nama,
                Text("Masukkan Jenis Kelamin :"),
                inputan_jenis_kelamin,
                Text("Masukkan Tanggal Lahir :"),
                Row(
                            controls=[
                                Container(
                                    content=inputan_tanggal_lahir,
                                    width=250
                                ),
                                Container(
                                    content=IconButton(
                                        icon=icons.DATE_RANGE_OUTLINED,
                                        icon_color=colors.BLUE,
                                        tooltip="Pilih Tanggal Check-in",
                                        on_click=lambda _: opsi_tanggal_lahir.pick_date(),
                                    ),
                                    width=50
                                ),
                            ],
                            spacing=0
                        ),
                Text("Masukkan Alamat :"),
                inputan_alamat,
                Row(
                    controls = [
                        ElevatedButton("S i m p a n", bgcolor=colors.BLUE_500, color=colors.WHITE, on_click = simpan_data_penduduk),
                        ElevatedButton("Batal", bgcolor=colors.BLUE_500, color=colors.WHITE, on_click = bersihkan_form_entri),
                    ],
                    alignment = MainAxisAlignment.CENTER,  # Menyusun tombol di tengah
                    spacing = 20,  # Menambahkan jarak antara tombol
                ),
            ],
            width = 300,  # Lebar bagian kiri
        ),
        border_radius = 20,
        border = border.all(color = colors.GREY_900, width = 0.5),
        padding = 20,
    )

    # Membuat bagian kanan dengan search field dan table
    form_kanan = Container(
        Column(
            controls = [
                Text("Tabel Data", size = 14, weight = FontWeight.BOLD),
                inputan_pencarian,  # Menambahkan search field di sini
                Row(
                    controls = [
                        tabel_data_penduduk,  # Menambahkan DataTable di sini
                    ],
                    scroll = "auto",  # Membolehkan scroll horizontal pada Row
                ),
                Row([btn_sebelumnya, btn_selanjutnya]),  # Menambahkan tombol navigasi halaman
            ],
            width = "auto",  # Lebar bagian kanan
            scroll = "auto",  # Membolehkan scroll horizontal pada Row
        ),
        width = 900,  # Lebar bagian kanan
        border_radius = 20,
        border = border.all(color = colors.GREY_900, width = 0.5),
        padding = 20,
    )

    # Menambahkan baris ke halaman
    return Container(  # Wrap seluruh Column ke dalam Container
        content = Column(
            controls = [
                # Baris pertama
                Row([
                        Icon(name = icons.PEOPLE_ALT_ROUNDED, size = 50, color = colors.BLUE_400),
                        Text("Data Penduduk", size = 30, weight = "bold")
                    ], alignment = MainAxisAlignment.CENTER),
                Row(
                    controls = [form_kiri, form_kanan],
                    alignment = MainAxisAlignment.START,  # Menyusun item di kiri
                    vertical_alignment = CrossAxisAlignment.START,  # Menyusun item di atas secara vertikal
                ),
                snack_bar_berhasil, snack_bar_gagal, opsi_tanggal_lahir
            ]
        ),
        margin = 10    # Memberikan jarak di luar container
    )

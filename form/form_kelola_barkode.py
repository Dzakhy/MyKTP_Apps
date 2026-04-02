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

# Fungsi untuk mengambil data penduduk
def ambil_data_penduduk():
    query = "SELECT id_penduduk, nama FROM penduduk ORDER BY nama"
    cursor.execute(query)
    data_penduduk = cursor.fetchall()
    return [dropdown.Option(f"{penduduk[0]} - {penduduk[1]}") for penduduk in data_penduduk]

# Fungsi untuk mengambil kode barkode dari tabel lain
def ambil_data_petugas():
    # Query untuk mengambil kode barkode dari tabel yang sesuai
    query = "SELECT nama_petugas FROM petugas ORDER BY nama_petugas"
    cursor.execute(query)

    # Mengambil semua baris data
    data_petugas = cursor.fetchall()

    # Mengubah data menjadi format yang bisa digunakan oleh dropdown (list of Option)
    return [dropdown.Option(petugas[0]) for petugas in data_petugas]

# Fungsi untuk mengambil data barkode dari database MySQL
def ambil_data_barkode():
    # Query untuk mengambil data barkode
    query = "SELECT barkode.id_barkode, penduduk.nama AS nama_penduduk, barkode.nama_petugas, barkode.kode_barkode, barkode.tanggal_dibuat FROM barkode JOIN penduduk ON barkode.id_penduduk = penduduk.id_penduduk ORDER BY barkode.id_barkode DESC"
    cursor.execute(query)

    # Mengambil semua baris data
    data_barkode = cursor.fetchall()

    return data_barkode

# Halaman kelola barkode
def form_kelola_barkode(page : Page):
     # Memanggil fungsi untuk memperbarui koneksi database
    renew_koneksi_db()

    # Mengambil data barkode dari database MySQL
    data_barkode = ambil_data_barkode()
    penduduk_options = ambil_data_penduduk()  # Mendapatkan data untuk dropdown kode barkode
    petugas_options = ambil_data_petugas()  # Mendapatkan data untuk dropdown kode barkode

    # Variabel untuk paginasi
    baris_data_per_hal = 5  # Jumlah baris per halaman
    hal_sekarang = 0  # Mulai dari halaman pertama

    # Membuat inputan untuk form entri
    inputan_pencarian = TextField(label = "Cari by Nama barkode", width = 300, autofocus = True) # Membuat TextField untuk pencarian
    inputan_id_barkode = TextField(visible = False, width = 300)  # Field ID yang disembunyikan
    inputan_id_penduduk = Dropdown(label="ID Nama", width=300, options=penduduk_options)
    inputan_nama_petugas = Dropdown(label="Nama Petugas", width=300, options=petugas_options)
    inputan_kode_barkode = TextField(label = "Kode Barkode", width = 300)
    inputan_tanggal_dibuat = TextField(label = "Tanggal Dibuat", width = 300)

    def ubah_tanggal_dibuat(e):
        tanggal = opsi_tanggal_dibuat.value
        inputan_tanggal_dibuat.value = tanggal.strftime("%Y-%m-%d")
        inputan_tanggal_dibuat.update()
        
    def opsi_tanggal_dibuat_dismissed(e):
        tanggal = opsi_tanggal_dibuat.value
        inputan_tanggal_dibuat.value = tanggal.strftime("%Y-%m-%d")
        inputan_tanggal_dibuat.update()

    opsi_tanggal_dibuat = DatePicker(
        on_change=ubah_tanggal_dibuat,
        on_dismiss=opsi_tanggal_dibuat_dismissed,
        first_date=datetime.today(),
        last_date=datetime.today() + timedelta(days=365),
    )

    snack_bar_berhasil = SnackBar( Text("Operasi berhasil"), bgcolor = "blue")
    snack_bar_gagal = SnackBar( Text("Operasi gagal"), bgcolor = "red")

    # Fungsi untuk membersihkan form entri
    def bersihkan_form_entri(e = None):
        inputan_id_barkode.value = ""
        inputan_id_penduduk.value = ""
        inputan_nama_petugas.value = ""
        inputan_kode_barkode.value = ""
        inputan_tanggal_dibuat.value = ""
        
        inputan_id_barkode.update()
        inputan_id_penduduk.update()
        inputan_nama_petugas.update()
        inputan_kode_barkode.update()
        inputan_tanggal_dibuat.update()

    # Fungsi untuk mengisi data barkode ke dalam form entri (edit data)
    def detail_data_barkode(e):
        inputan_id_barkode.value = e.control.data[0]
        inputan_id_penduduk.value = e.control.data[1]
        inputan_nama_petugas.value = e.control.data[2]
        inputan_kode_barkode.value = e.control.data[3]
        inputan_tanggal_dibuat.value = e.control.data[4]
        
        inputan_id_barkode.update()
        inputan_id_penduduk.update()
        inputan_nama_petugas.update()
        inputan_kode_barkode.update()
        inputan_tanggal_dibuat.update()

    # Fungsi untuk menyimpan data barkode ke database
    def simpan_data_barkode(e):
        try:
            # Jika ID kosong, lakukan INSERT
            if not inputan_id_barkode.value:
                sql = "INSERT INTO barkode (id_penduduk, nama_petugas, kode_barkode, tanggal_dibuat) VALUES (%s, %s, %s, %s)"
                val = (inputan_id_penduduk.value, inputan_nama_petugas.value, inputan_kode_barkode.value, inputan_tanggal_dibuat.value)
            else:
                # Jika ID ada, lakukan UPDATE
                sql = "UPDATE barkode SET id_penduduk = %s, nama_petugas = %s, kode_barkode = %s, tanggal_dibuat = %s WHERE id_barkode = %s"
                val = (inputan_id_penduduk.value, inputan_nama_petugas.value, inputan_kode_barkode.value, inputan_tanggal_dibuat.value, inputan_id_barkode.value)
            
            cursor.execute(sql, val)
            koneksi_db.commit()

            # Perbarui data setelah simpan
            print(f"Data {'ditambahkan' if not inputan_id_barkode.value else 'diperbarui'}!")
            data_barkode = ambil_data_barkode()
            nonlocal filtered_data_barkode
            filtered_data_barkode = data_barkode
            update_baris_data_barkode()

            # Bersihkan form entri
            bersihkan_form_entri()

            # Menampilkan snack bar sukses
            snack_bar_berhasil.open = True
            snack_bar_berhasil.update()

        except Exception as e:
            print(e)
            print("Ada yang error!")

    # Fungsi untuk menghapus data barkode
    def hapus_data_barkode(e):
        try:
            sql = "DELETE FROM barkode WHERE id_barkode = %s"
            val = (e.control.data,)
            cursor.execute(sql, val)
            koneksi_db.commit()
            print(cursor.rowcount, "Data di hapus!")

            # Setelah data dihapus, ambil kembali data barkode dan update tabel
            data_barkode = ambil_data_barkode()  # Mengambil kembali data barkode yang terbaru dari database

            # Reset data yang telah difilter menjadi data terbaru
            nonlocal filtered_data_barkode
            filtered_data_barkode = data_barkode  # Set data yang difilter menjadi data terbaru

            # Memperbarui baris data barkode di tabel berdasarkan data yang sudah difilter
            update_baris_data_barkode()

            # Menampilkan snack bar sukses
            snack_bar_berhasil.open = True
            snack_bar_berhasil.update()
            bersihkan_form_entri()
            
        except Exception as e:
            print(e)
            print("Ada yang error!")

    # Variabel untuk menyimpan data barkode yang telah difilter
    filtered_data_barkode = data_barkode

    # Fungsi untuk memfilter data barkode berdasarkan input di search field
    def filter_barkode(e):
        data_barkode = ambil_data_barkode()  # Mengambil kembali data barkode yang terbaru dari database
        query_pencarian = inputan_pencarian.value.lower()  # Mendapatkan kata pencarian dalam huruf kecil
        nonlocal filtered_data_barkode
        # Memfilter data barkode berdasarkan barkodename (tidak peka huruf besar/kecil)
        filtered_data_barkode = [barkode_kolom for barkode_kolom in data_barkode if query_pencarian in barkode_kolom[2].lower()]
        update_baris_data_barkode()  # Memperbarui DataTable setelah difilter

    # Menghubungkan fungsi filter dengan perubahan nilai di search field
    inputan_pencarian.on_change = filter_barkode

    # Fungsi untuk membuat DataRow berdasarkan data barkode yang sudah difilter
    def update_baris_data_barkode():
        nonlocal baris_data_barkode
        # Menghitung indeks mulai dan akhir berdasarkan halaman saat ini
        index_mulai = hal_sekarang * baris_data_per_hal
        index_selesai = index_mulai + baris_data_per_hal
        hal_data = filtered_data_barkode[index_mulai:index_selesai]  # Mendapatkan data sesuai dengan halaman yang aktif
        
        baris_data_barkode = [
            DataRow(
                cells=[
                    DataCell(Text(str(index_mulai + i + 1))),  # Nomor urut otomatis (indeks mulai dari 1)
                    DataCell(Text(barkode_kolom[1])),  # kode
                    DataCell(Text(barkode_kolom[2])),  # kode
                    DataCell(Text(barkode_kolom[3])),  # kode
                    DataCell(Text(barkode_kolom[4])),  # tanggal
                    DataCell(
                        Row([
                            IconButton("create", icon_color = "grey", data = barkode_kolom, on_click = detail_data_barkode),
                            IconButton("delete", icon_color = "red", data = barkode_kolom[0], on_click = hapus_data_barkode),
                        ])
                    ),
                ]
            )
            for i, barkode_kolom in enumerate(hal_data)
        ]
        
        # Memperbarui DataTable dengan baris yang sudah difilter
        tabel_data_barkode.rows = baris_data_barkode
        tabel_data_barkode.update()  # Menyegarkan DataTable untuk menampilkan baris yang sudah diperbarui

    # Inisialisasi pembuatan DataRow berdasarkan data barkode yang sudah difilter
    baris_data_barkode = [
        DataRow(
            cells = [
                DataCell(Text(str(i + 1))),  # Nomor urut otomatis (indeks mulai dari 1)
                DataCell(Text(barkode_kolom[1])),  # kode
                DataCell(Text(barkode_kolom[2])),  # tanggal
                DataCell(Text(barkode_kolom[3])),  # tanggal
                DataCell(Text(barkode_kolom[4])),  # tanggal
                DataCell(
                    Row([
                        IconButton("create", icon_color = "grey", data = barkode_kolom, on_click = detail_data_barkode),
                        IconButton("delete", icon_color = "red", data = barkode_kolom[0], on_click = hapus_data_barkode),
                    ])
                ),
            ]
        )
        for i, barkode_kolom in enumerate(filtered_data_barkode[:baris_data_per_hal])
    ]
    
    # Membuat DataTable dan menyimpannya dalam variabel
    tabel_data_barkode = DataTable(
        columns = [
            DataColumn(Text("No.")),
            DataColumn(Text("ID Nama")),
            DataColumn(Text("Nama Petugas")),
            DataColumn(Text("Kode Barkode")),
            DataColumn(Text("Tanggal Dibuat")),
            DataColumn(Text("Opsi")),
        ],
        rows = baris_data_barkode,  # Menggunakan baris yang dibuat secara dinamis berdasarkan data yang sudah difilter
        width = "auto",  # Menyesuaikan lebar secara otomatis berdasarkan konten
    )

    # Kontrol untuk tombol navigasi pagination
    def pergi_hal_sebelumnya(e):
        nonlocal hal_sekarang
        if hal_sekarang > 0:
            hal_sekarang -= 1
            update_baris_data_barkode()  # Memperbarui tabel dengan data halaman baru

    def pergi_hal_selanjutnya(e):
        nonlocal hal_sekarang
        if (hal_sekarang + 1) * baris_data_per_hal < len(filtered_data_barkode):
            hal_sekarang += 1
            update_baris_data_barkode()  # Memperbarui tabel dengan data halaman baru

    btn_sebelumnya = ElevatedButton("Sebelumnya", bgcolor=colors.BLUE_500, color=colors.WHITE, on_click = pergi_hal_sebelumnya)
    btn_selanjutnya = ElevatedButton("Berikutnya", bgcolor=colors.BLUE_500, color=colors.WHITE, on_click = pergi_hal_selanjutnya)

    # Membuat bagian kiri dengan form
    form_kiri = Container(
        Column(
            controls = [
                Text("Form Entri", size = 14, weight = FontWeight.BOLD),
                inputan_id_barkode,
                Text("Masukkan ID Nama :"),
                inputan_id_penduduk,
                Text("Masukkan Nama Petugas :"),
                inputan_nama_petugas,
                Text("Masukkan Kode Barkode :"),
                inputan_kode_barkode,
                Text("Masukkan Tanggal Dibuat :"),
                 Row(
                            controls=[
                                Container(
                                    content=inputan_tanggal_dibuat,
                                    width=250
                                ),
                                Container(
                                    content=IconButton(
                                        icon=icons.DATE_RANGE_OUTLINED,
                                        icon_color=colors.BLUE,
                                        tooltip="Pilih Tanggal Check-out",
                                        on_click=lambda _: opsi_tanggal_dibuat.pick_date(),
                                    ),
                                    width=50
                                ),
                            ],
                            spacing=0
                        ),
                Row(
                    controls = [
                        ElevatedButton("S i m p a n", bgcolor=colors.BLUE_500, color=colors.WHITE, on_click = simpan_data_barkode),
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
                tabel_data_barkode,  # Menambahkan DataTable di sini
                Row([btn_sebelumnya, btn_selanjutnya]),  # Menambahkan tombol navigasi di sini
            ],
            width = "auto",  # Lebar bagian kanan
        ),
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
                        Icon(name = icons.ADD_BOX_ROUNDED, size = 50, color = colors.BLUE_400),
                        Text("Kelola Barkode", size = 30, weight = "bold")
                    ], alignment = MainAxisAlignment.CENTER),
                Row(
                    controls = [form_kiri, form_kanan],
                    alignment = MainAxisAlignment.START,  # Menyusun item di kiri
                    vertical_alignment = CrossAxisAlignment.START,  # Menyusun item di atas secara vertikal
                ),
                snack_bar_berhasil, snack_bar_gagal, opsi_tanggal_dibuat
            ]
        ),
        margin = 10    # Memberikan jarak di luar container
    )

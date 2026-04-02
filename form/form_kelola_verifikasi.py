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

# Fungsi untuk mengambil kode barkode dari tabel lain
def ambil_kode_barkode():
    # Query untuk mengambil kode barkode dari tabel yang sesuai
    query = "SELECT id_barkode, kode_barkode FROM barkode ORDER BY kode_barkode"
    cursor.execute(query)

    # Mengambil semua baris data
    data_barkode = cursor.fetchall()

    # Mengubah data menjadi format yang bisa digunakan oleh dropdown (list of Option)
    return [dropdown.Option(f"{barkode[0]} - {barkode[1]}") for barkode in data_barkode]

# Fungsi untuk mengambil data verifikasi dari database MySQL
def ambil_data_verifikasi():
    # Query untuk mengambil data verifikasi
    query = "SELECT id_verifikasi, id_barkode, status_verifikasi, catatan, tanggal_verifikasi FROM verifikasi ORDER BY id_verifikasi DESC"
    cursor.execute(query)

    # Mengambil semua baris data
    data_verifikasi = cursor.fetchall()

    return data_verifikasi

# Halaman kelola verifikasi
def form_kelola_verifikasi(page : Page):
    # Memanggil fungsi untuk memperbarui koneksi database
    renew_koneksi_db()

    # Mengambil data verifikasi dari database MySQL
    data_verifikasi = ambil_data_verifikasi()
    kode_barkode_options = ambil_kode_barkode()  # Mendapatkan data untuk dropdown kode barkode


    # Variabel untuk paginasi
    baris_data_per_hal = 5  # Jumlah baris per halaman
    hal_sekarang = 0  # Mulai dari halaman pertama

    # Membuat inputan untuk form entri
    inputan_pencarian = TextField(label = "Cari by Nama verifikasi", width = 300, autofocus = True) # Membuat TextField untuk pencarian
    inputan_id_verifikasi = TextField(visible = False, width = 300)  # Field ID yang disembunyikan
    inputan_id_barkode = Dropdown(label="ID Barkode", width=300, options=kode_barkode_options)
    inputan_status_verifikasi = Dropdown(label = "Status Verifikasi", width = 300, options = [dropdown.Option("Pending"), dropdown.Option("Diterima"), dropdown.Option("Ditolak")])
    inputan_catatan = TextField(label = "Catatan", width = 300)
    inputan_tanggal_verifikasi = TextField(label = "Tanggal Verifikasi", width = 300)

    def ubah_tanggal_verifikasi(e):
        tanggal = opsi_tanggal_verifikasi.value
        inputan_tanggal_verifikasi.value = tanggal.strftime("%Y-%m-%d")
        inputan_tanggal_verifikasi.update()
        
    def opsi_tanggal_verifikasi_dismissed(e):
        tanggal = opsi_tanggal_verifikasi.value
        inputan_tanggal_verifikasi.value = tanggal.strftime("%Y-%m-%d")
        inputan_tanggal_verifikasi.update()

    opsi_tanggal_verifikasi = DatePicker(
        on_change=ubah_tanggal_verifikasi,
        on_dismiss=opsi_tanggal_verifikasi_dismissed,
        first_date=datetime.today(),
        last_date=datetime.today() + timedelta(days=365),
    )

    snack_bar_berhasil = SnackBar( Text("Operasi berhasil"), bgcolor = "blue")
    snack_bar_gagal = SnackBar( Text("Operasi gagal"), bgcolor = "red")

    # Fungsi untuk membersihkan form entri
    def bersihkan_form_entri(e = None):
        inputan_id_verifikasi.value = ""
        inputan_id_barkode.value = ""
        inputan_status_verifikasi.value = ""
        inputan_catatan.value = ""
        inputan_tanggal_verifikasi.value = ""
        
        inputan_id_verifikasi.update()
        inputan_id_barkode.update()
        inputan_status_verifikasi.update()
        inputan_catatan.update()
        inputan_tanggal_verifikasi.update()

    # Fungsi untuk mengisi data verifikasi ke dalam form entri (edit data)
    def detail_data_verifikasi(e):
        inputan_id_verifikasi.value = e.control.data[0]
        inputan_id_barkode.value = e.control.data[1]
        inputan_status_verifikasi.value = e.control.data[2]
        inputan_catatan.value = e.control.data[3]
        inputan_tanggal_verifikasi.value = e.control.data[4]
        
        inputan_id_verifikasi.update()
        inputan_id_barkode.update()
        inputan_status_verifikasi.update()
        inputan_catatan.update()
        inputan_tanggal_verifikasi.update()

    # Fungsi untuk menyimpan data verifikasi ke database
    def simpan_data_verifikasi(e):
        try:
            if (inputan_id_verifikasi.value == ''):
                sql = "INSERT INTO verifikasi (id_verifikasi, id_barkode, status_verifikasi, catatan, tanggal_verifikasi) VALUES (%s, %s, %s, %s, %s)"
                # Mengambil ID barkode dari dropdown yang dipilih
                val = ('', inputan_id_barkode.value, inputan_status_verifikasi.value, inputan_catatan.value, inputan_tanggal_verifikasi.value)
            else:
                sql = "UPDATE verifikasi SET id_barkode = %s, status_verifikasi = %s, catatan = %s, tanggal_verifikasi = %s WHERE id_verifikasi = %s"
                val = (inputan_id_barkode.value, inputan_status_verifikasi.value, inputan_catatan.value, inputan_tanggal_verifikasi.value, inputan_id_verifikasi.value)
            
            cursor.execute(sql, val)
            koneksi_db.commit()
            print(cursor.rowcount, "Data di simpan!")

            data_verifikasi = ambil_data_verifikasi()  # Mengambil kembali data verifikasi yang terbaru dari database
            nonlocal filtered_data_verifikasi
            filtered_data_verifikasi = data_verifikasi  # Set data yang difilter menjadi data terbaru

            update_baris_data_verifikasi()
            bersihkan_form_entri()

            snack_bar_berhasil.open = True
            snack_bar_berhasil.update()

        except Exception as e:
            print(e)
            print("Ada yang error!")



    # Fungsi untuk menghapus data verifikasi
    def hapus_data_verifikasi(e):
        try:
            sql = "DELETE FROM verifikasi WHERE id_verifikasi = %s"
            val = (e.control.data,)
            cursor.execute(sql, val)
            koneksi_db.commit()
            print(cursor.rowcount, "Data di hapus!")

            # Setelah data dihapus, ambil kembali data verifikasi dan update tabel
            data_verifikasi = ambil_data_verifikasi()  # Mengambil kembali data verifikasi yang terbaru dari database

            # Reset data yang telah difilter menjadi data terbaru
            nonlocal filtered_data_verifikasi
            filtered_data_verifikasi = data_verifikasi  # Set data yang difilter menjadi data terbaru

            # Memperbarui baris data verifikasi di tabel berdasarkan data yang sudah difilter
            update_baris_data_verifikasi()

            # Menampilkan snack bar sukses
            snack_bar_berhasil.open = True
            snack_bar_berhasil.update()
            bersihkan_form_entri()
            
        except Exception as e:
            print(e)
            print("Ada yang error!")

    # Variabel untuk menyimpan data verifikasi yang telah difilter
    filtered_data_verifikasi = data_verifikasi

    # Fungsi untuk memfilter data verifikasi berdasarkan input di search field
    def filter_verifikasi(e):
        data_verifikasi = ambil_data_verifikasi()  # Mengambil kembali data verifikasi yang terbaru dari database
        query_pencarian = inputan_pencarian.value.lower()  # Mendapatkan kata pencarian dalam huruf kecil
        nonlocal filtered_data_verifikasi
        # Memfilter data verifikasi berdasarkan verifikasiname (tidak peka huruf besar/kecil)
        filtered_data_verifikasi = [verifikasi_kolom for verifikasi_kolom in data_verifikasi if query_pencarian in verifikasi_kolom[2].lower()]
        update_baris_data_verifikasi()  # Memperbarui DataTable setelah difilter

    # Menghubungkan fungsi filter dengan perubahan nilai di search field
    inputan_pencarian.on_change = filter_verifikasi

    # Fungsi untuk membuat DataRow berdasarkan data verifikasi yang sudah difilter
    def update_baris_data_verifikasi():
        nonlocal baris_data_verifikasi
        # Menghitung indeks mulai dan akhir berdasarkan halaman saat ini
        index_mulai = hal_sekarang * baris_data_per_hal
        index_selesai = index_mulai + baris_data_per_hal
        hal_data = filtered_data_verifikasi[index_mulai:index_selesai]  # Mendapatkan data sesuai dengan halaman yang aktif
        
        baris_data_verifikasi = [
            DataRow(
                cells=[
                    DataCell(Text(str(index_mulai + i + 1))),  # Nomor urut otomatis (indeks mulai dari 1)
                    DataCell(Text(verifikasi_kolom[1])),  # kode
                    DataCell(Text(verifikasi_kolom[2])),  # tanggal
                    DataCell(Text(verifikasi_kolom[3])),  # tanggal
                    DataCell(Text(verifikasi_kolom[4])),  # tanggal
                    DataCell(
                        Row([
                            IconButton("create", icon_color = "grey", data = verifikasi_kolom, on_click = detail_data_verifikasi),
                            IconButton("delete", icon_color = "red", data = verifikasi_kolom[0], on_click = hapus_data_verifikasi),
                        ])
                    ),
                ]
            )
            for i, verifikasi_kolom in enumerate(hal_data)
        ]
        
        # Memperbarui DataTable dengan baris yang sudah difilter
        tabel_data_verifikasi.rows = baris_data_verifikasi
        tabel_data_verifikasi.update()  # Menyegarkan DataTable untuk menampilkan baris yang sudah diperbarui

    # Inisialisasi pembuatan DataRow berdasarkan data verifikasi yang sudah difilter
    baris_data_verifikasi = [
        DataRow(
            cells = [
                DataCell(Text(str(i + 1))),  # Nomor urut otomatis (indeks mulai dari 1)
                DataCell(Text(verifikasi_kolom[1])),  # kode
                DataCell(Text(verifikasi_kolom[2])),  # tanggal
                DataCell(Text(verifikasi_kolom[3])),  # tanggal
                DataCell(Text(verifikasi_kolom[4])),  # tanggal
                DataCell(
                    Row([
                        IconButton("create", icon_color = "grey", data = verifikasi_kolom, on_click = detail_data_verifikasi),
                        IconButton("delete", icon_color = "red", data = verifikasi_kolom[0], on_click = hapus_data_verifikasi),
                    ])
                ),
            ]
        )
        for i, verifikasi_kolom in enumerate(filtered_data_verifikasi[:baris_data_per_hal])
    ]
    
    # Membuat DataTable dan menyimpannya dalam variabel
    tabel_data_verifikasi = DataTable(
        columns = [
            DataColumn(Text("No.")),
            DataColumn(Text("ID Barkode")),
            DataColumn(Text("Status Verifikasi")),
            DataColumn(Text("Catatan")),
            DataColumn(Text("Tanggal Verifikasi")),
            DataColumn(Text("Opsi")),
        ],
        rows = baris_data_verifikasi,  # Menggunakan baris yang dibuat secara dinamis berdasarkan data yang sudah difilter
        width = "auto",  # Menyesuaikan lebar secara otomatis berdasarkan konten
    )

    # Kontrol untuk tombol navigasi pagination
    def pergi_hal_sebelumnya(e):
        nonlocal hal_sekarang
        if hal_sekarang > 0:
            hal_sekarang -= 1
            update_baris_data_verifikasi()  # Memperbarui tabel dengan data halaman baru

    def pergi_hal_selanjutnya(e):
        nonlocal hal_sekarang
        if (hal_sekarang + 1) * baris_data_per_hal < len(filtered_data_verifikasi):
            hal_sekarang += 1
            update_baris_data_verifikasi()  # Memperbarui tabel dengan data halaman baru

    btn_sebelumnya = ElevatedButton("Sebelumnya", bgcolor=colors.BLUE_500, color=colors.WHITE, on_click = pergi_hal_sebelumnya)
    btn_selanjutnya = ElevatedButton("Berikutnya", bgcolor=colors.BLUE_500, color=colors.WHITE, on_click = pergi_hal_selanjutnya)

    # Membuat bagian kiri dengan form
    form_kiri = Container(
        Column(
            controls = [
                Text("Form Entri", size = 14, weight = FontWeight.BOLD),
                inputan_id_verifikasi,
                Text("Masukkan ID Barkode :"),
                inputan_id_barkode,
                Text("Masukkan Status Verifikasi :"),
                inputan_status_verifikasi,
                Text("Masukkan Catatan :"),
                inputan_catatan,
                Text("Masukkan Tanggal Verifikasi :"),
                Row(
                            controls=[
                                Container(
                                    content=inputan_tanggal_verifikasi,
                                    width=250
                                ),
                                Container(
                                    content=IconButton(
                                        icon=icons.DATE_RANGE_OUTLINED,
                                        icon_color=colors.BLUE,
                                        tooltip="Pilih Tanggal Check-in",
                                        on_click=lambda _: opsi_tanggal_verifikasi.pick_date(),
                                    ),
                                    width=50
                                ),
                            ],
                            spacing=0
                        ),
                Row(
                    controls = [
                        ElevatedButton("S i m p a n", bgcolor=colors.BLUE_500, color=colors.WHITE, on_click = simpan_data_verifikasi),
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
                tabel_data_verifikasi,  # Menambahkan DataTable di sini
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
                        Icon(name = icons.VERIFIED_ROUNDED, size = 50, color = colors.BLUE_400),
                        Text("Kelola Verifikasi", size = 30, weight = "bold")
                    ], alignment = MainAxisAlignment.CENTER),
                Row(
                    controls = [form_kiri, form_kanan],
                    alignment = MainAxisAlignment.START,  # Menyusun item di kiri
                    vertical_alignment = CrossAxisAlignment.START,  # Menyusun item di atas secara vertikal
                ),
                snack_bar_berhasil, snack_bar_gagal, opsi_tanggal_verifikasi
            ]
        ),
        margin = 10    # Memberikan jarak di luar container
    )

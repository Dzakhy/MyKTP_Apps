from flet import *
import mysql.connector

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

# Fungsi untuk mengambil data petugas dari database MySQL
def ambil_data_petugas():
    # Query untuk mengambil data petugas
    query = "SELECT * FROM petugas ORDER BY id_petugas DESC"
    cursor.execute(query)

    # Mengambil semua baris data
    data_petugas = cursor.fetchall()

    return data_petugas

# Halaman kelola petugas
def form_kelola_petugas(page : Page):
     # Memanggil fungsi untuk memperbarui koneksi database
    renew_koneksi_db()

    # Mengambil data petugas dari database MySQL
    data_petugas = ambil_data_petugas()

    # Variabel untuk paginasi
    baris_data_per_hal = 5  # Jumlah baris per halaman
    hal_sekarang = 0  # Mulai dari halaman pertama

    # Membuat inputan untuk form entri
    inputan_pencarian = TextField(label = "Cari by Nama petugas", width = 300, autofocus = True) # Membuat TextField untuk pencarian
    inputan_id_petugas = TextField(visible = False, width = 300)  # Field ID yang disembunyikan
    inputan_nama_petugas = TextField(label = "Nama Petugas", width = 300)
    inputan_no_petugas = TextField(label = "No Petugas", width = 300)
    snack_bar_berhasil = SnackBar( Text("Operasi berhasil"), bgcolor = "blue")
    snack_bar_gagal = SnackBar( Text("Operasi gagal"), bgcolor = "red")

    # Fungsi untuk membersihkan form entri
    def bersihkan_form_entri(e = None):
        inputan_id_petugas.value = ""
        inputan_nama_petugas.value = ""
        inputan_no_petugas.value = ""
        
        inputan_id_petugas.update()
        inputan_nama_petugas.update()
        inputan_no_petugas.update()

    # Fungsi untuk mengisi data petugas ke dalam form entri (edit data)
    def detail_data_petugas(e):
        inputan_id_petugas.value = e.control.data[0]
        inputan_nama_petugas.value = e.control.data[1]
        inputan_no_petugas.value = e.control.data[2]
        
        inputan_id_petugas.update()
        inputan_nama_petugas.update()
        inputan_no_petugas.update()

    # Fungsi untuk menyimpan data petugas ke database
    def simpan_data_petugas(e):
        try:
            if (inputan_id_petugas.value == '') :
                sql = "INSERT INTO petugas (id_petugas, nama_petugas, no_petugas) VALUES(%s, %s, %s)"
                val = ('', inputan_nama_petugas.value, inputan_no_petugas.value)
            else :
                sql = "UPDATE petugas SET nama_petugas = %s, no_petugas = %s WHERE id_petugas = %s"
                val = (inputan_nama_petugas.value, inputan_no_petugas.value, inputan_id_petugas.value)
            
            cursor.execute(sql, val)
            koneksi_db.commit()
            print(cursor.rowcount, "Data di simpan!")
            
            data_petugas = ambil_data_petugas()  # Mengambil kembali data petugas yang terbaru dari database
            # Reset data yang telah difilter menjadi data terbaru
            nonlocal filtered_data_petugas
            filtered_data_petugas = data_petugas  # Set data yang difilter menjadi data terbaru

            # Memperbarui baris data petugas di tabel berdasarkan data yang sudah difilter
            update_baris_data_petugas()
            bersihkan_form_entri()

            # Menampilkan snack bar sukses
            snack_bar_berhasil.open = True
            snack_bar_berhasil.update()

        except Exception as e:
            print(e)
            print("Ada yang error!")

    # Fungsi untuk menghapus data petugas
    def hapus_data_petugas(e):
        try:
            sql = "DELETE FROM petugas WHERE id_petugas = %s"
            val = (e.control.data,)
            cursor.execute(sql, val)
            koneksi_db.commit()
            print(cursor.rowcount, "Data di hapus!")

            # Setelah data dihapus, ambil kembali data petugas dan update tabel
            data_petugas = ambil_data_petugas()  # Mengambil kembali data petugas yang terbaru dari database

            # Reset data yang telah difilter menjadi data terbaru
            nonlocal filtered_data_petugas
            filtered_data_petugas = data_petugas  # Set data yang difilter menjadi data terbaru

            # Memperbarui baris data petugas di tabel berdasarkan data yang sudah difilter
            update_baris_data_petugas()

            # Menampilkan snack bar sukses
            snack_bar_berhasil.open = True
            snack_bar_berhasil.update()
            bersihkan_form_entri()
            
        except Exception as e:
            print(e)
            print("Ada yang error!")

    # Variabel untuk menyimpan data petugas yang telah difilter
    filtered_data_petugas = data_petugas

    # Fungsi untuk memfilter data petugas berdasarkan input di search field
    def filter_petugas(e):
        data_petugas = ambil_data_petugas()  # Mengambil kembali data petugas yang terbaru dari database
        query_pencarian = inputan_pencarian.value.lower()  # Mendapatkan kata pencarian dalam huruf kecil
        nonlocal filtered_data_petugas
        # Memfilter data petugas berdasarkan petugasname (tidak peka huruf besar/kecil)
        filtered_data_petugas = [petugas_kolom for petugas_kolom in data_petugas if query_pencarian in petugas_kolom[2].lower()]
        update_baris_data_petugas()  # Memperbarui DataTable setelah difilter

    # Menghubungkan fungsi filter dengan perubahan nilai di search field
    inputan_pencarian.on_change = filter_petugas

    # Fungsi untuk membuat DataRow berdasarkan data petugas yang sudah difilter
    def update_baris_data_petugas():
        nonlocal baris_data_petugas
        # Menghitung indeks mulai dan akhir berdasarkan halaman saat ini
        index_mulai = hal_sekarang * baris_data_per_hal
        index_selesai = index_mulai + baris_data_per_hal
        hal_data = filtered_data_petugas[index_mulai:index_selesai]  # Mendapatkan data sesuai dengan halaman yang aktif
        
        baris_data_petugas = [
            DataRow(
                cells=[
                    DataCell(Text(str(index_mulai + i + 1))),  # Nomor urut otomatis (indeks mulai dari 1)
                    DataCell(Text(petugas_kolom[1])),  # kode
                    DataCell(Text(petugas_kolom[2])),  # kode
                    DataCell(
                        Row([
                            IconButton("create", icon_color = "grey", data = petugas_kolom, on_click = detail_data_petugas),
                            IconButton("delete", icon_color = "red", data = petugas_kolom[0], on_click = hapus_data_petugas),
                        ])
                    ),
                ]
            )
            for i, petugas_kolom in enumerate(hal_data)
        ]
        
        # Memperbarui DataTable dengan baris yang sudah difilter
        tabel_data_petugas.rows = baris_data_petugas
        tabel_data_petugas.update()  # Menyegarkan DataTable untuk menampilkan baris yang sudah diperbarui

    # Inisialisasi pembuatan DataRow berdasarkan data petugas yang sudah difilter
    baris_data_petugas = [
        DataRow(
            cells = [
                DataCell(Text(str(i + 1))),  # Nomor urut otomatis (indeks mulai dari 1)
                DataCell(Text(petugas_kolom[1])),  # kode
                DataCell(Text(petugas_kolom[2])),  # tanggal
                DataCell(
                    Row([
                        IconButton("create", icon_color = "grey", data = petugas_kolom, on_click = detail_data_petugas),
                        IconButton("delete", icon_color = "red", data = petugas_kolom[0], on_click = hapus_data_petugas),
                    ])
                ),
            ]
        )
        for i, petugas_kolom in enumerate(filtered_data_petugas[:baris_data_per_hal])
    ]
    
    # Membuat DataTable dan menyimpannya dalam variabel
    tabel_data_petugas = DataTable(
        columns = [
            DataColumn(Text("No.")),
            DataColumn(Text("Nama Petugas")),
            DataColumn(Text("No Petugas")),
            DataColumn(Text("Opsi")),
        ],
        rows = baris_data_petugas,  # Menggunakan baris yang dibuat secara dinamis berdasarkan data yang sudah difilter
        width = "auto",  # Menyesuaikan lebar secara otomatis berdasarkan konten
    )

    # Kontrol untuk tombol navigasi pagination
    def pergi_hal_sebelumnya(e):
        nonlocal hal_sekarang
        if hal_sekarang > 0:
            hal_sekarang -= 1
            update_baris_data_petugas()  # Memperbarui tabel dengan data halaman baru

    def pergi_hal_selanjutnya(e):
        nonlocal hal_sekarang
        if (hal_sekarang + 1) * baris_data_per_hal < len(filtered_data_petugas):
            hal_sekarang += 1
            update_baris_data_petugas()  # Memperbarui tabel dengan data halaman baru

    btn_sebelumnya = ElevatedButton("Sebelumnya", bgcolor=colors.BLUE_500, color=colors.WHITE, on_click = pergi_hal_sebelumnya)
    btn_selanjutnya = ElevatedButton("Berikutnya", bgcolor=colors.BLUE_500, color=colors.WHITE, on_click = pergi_hal_selanjutnya)

    # Membuat bagian kiri dengan form
    form_kiri = Container(
        Column(
            controls = [
                Text("Form Entri", size = 14, weight = FontWeight.BOLD),
                inputan_id_petugas,
                Text("Nama Petugas"),
                inputan_nama_petugas,
                Text("Masukkan No Petugas :"),
                inputan_no_petugas,
                Row(
                    controls = [
                        ElevatedButton("S i m p a n", bgcolor=colors.BLUE_500, color=colors.WHITE, on_click = simpan_data_petugas),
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
                tabel_data_petugas,  # Menambahkan DataTable di sini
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
                        Icon(name = icons.ADMIN_PANEL_SETTINGS, size = 50, color = colors.BLUE_400),
                        Text("Kelola petugas", size = 30, weight = "bold")
                    ], alignment = MainAxisAlignment.CENTER),
                Row(
                    controls = [form_kiri, form_kanan],
                    alignment = MainAxisAlignment.START,  # Menyusun item di kiri
                    vertical_alignment = CrossAxisAlignment.START,  # Menyusun item di atas secara vertikal
                ),
                snack_bar_berhasil, snack_bar_gagal
            ]
        ),
        margin = 10    # Memberikan jarak di luar container
    )

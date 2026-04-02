from flet import *
import mysql.connector
import os
import webbrowser


# Fungsi untuk membuat koneksi baru ke database
def renew_koneksi_db():
    try:
        global koneksi_db, cursor
        if 'koneksi_db' in globals() and koneksi_db.is_connected():
            cursor.close()
            koneksi_db.close()
            print("Koneksi database lama ditutup.")

        koneksi_db = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            # port="4306",
            database="mad_uas_202153143"
        )
        cursor = koneksi_db.cursor(dictionary=True)
        print("Koneksi database berhasil diperbarui!")
    except mysql.connector.Error as err:
        print(f"Terjadi kesalahan koneksi database: {err}")


# Fungsi untuk mengambil data penduduk dari database MySQL
def ambil_data_penduduk():
    query = (
       "SELECT penduduk.nik, penduduk.nama, barkode.kode_barkode, verifikasi.status_verifikasi FROM penduduk LEFT JOIN barkode USING(id_penduduk) LEFT JOIN verifikasi USING(id_barkode) ORDER BY penduduk.id_penduduk DESC"
    )
    cursor.execute(query)
    return cursor.fetchall()


# Halaman kelola laporan
def form_kelola_informasi(page: Page):
    renew_koneksi_db()

    # Fungsi untuk menampilkan data pada tabel read-only
    def tampilkan_data(e=None):
        data_orang = ambil_data_penduduk()
        rows = []
        for i, row in enumerate(data_orang, start=1):
            rows.append(
                DataRow(cells=[
                    DataCell(Text(str(i), selectable=False)),
                    DataCell(Text(row['nik'], selectable=False)),
                    DataCell(Text(row['nama'], selectable=False)),
                    DataCell(Text(row['kode_barkode'], selectable=False)),
                    DataCell(Text(row['status_verifikasi'], selectable=False))
                ])
            )
        preview_table.rows = rows
        page.update()

    # Membuat bagian kiri dengan tombol tampilkan data
    form_kiri = Container(
        content=Column(
            controls=[
                ElevatedButton(
                    "Tampilkan Data",
                    icon=icons.VIEW_COMFY,
                    bgcolor=colors.BLUE_500, 
                    color=colors.WHITE,
                    on_click=tampilkan_data
                )
            ],
            alignment=MainAxisAlignment.START
        ),
        width=300,
        border_radius=20,
        border=border.all(color=colors.GREY_900, width=0.5),
        padding=20,
    )

    # Membuat tabel untuk menampilkan data
    preview_table = DataTable(
        columns=[
            DataColumn(label=Text("No.")),
            DataColumn(label=Text("NIK")),
            DataColumn(label=Text("Nama")),
            DataColumn(label=Text("Kode Barkode")),
            DataColumn(label=Text("Status Verifikasi"))
        ],
        rows=[]
    )

    form_kanan = Container(
        content=Column(
            controls=[
                Text("Data Penduduk", size=20, weight="bold"),
                Row(
                    controls=[preview_table],
                    scroll="auto",
                ),
            ],
            alignment=MainAxisAlignment.START,
            scroll="auto",
        ),
        width=700,
        border_radius=20,
        border=border.all(color=colors.GREY_900, width=0.5),
        padding=20
    )

    return Container(
        content=Column(
            controls=[
                Row(
                    controls=[
                        Icon(name=icons.LOCAL_POST_OFFICE, size=50, color=colors.BLUE_400),
                        Text("Informasi", size=30, weight="bold")
                    ],
                    alignment=MainAxisAlignment.CENTER
                ),
                Row(
                    controls=[form_kiri, form_kanan],
                    alignment=MainAxisAlignment.START,
                    vertical_alignment=CrossAxisAlignment.START,
                )
            ]
        ),
        margin=10
    )

from flet import *
import mysql.connector
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph
from reportlab.lib.styles import getSampleStyleSheet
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


# Fungsi untuk membuat PDF pratinjau
def buat_pdf_pratinjau(data_orang):
    pdf_file = "Laporan Akhir.pdf"
    c = canvas.Canvas(pdf_file, pagesize=A4)
    width, height = A4

    # Tambahkan ikon di header
    logo_laporan = "logo_report.png"
    if os.path.exists(logo_laporan):
        c.drawImage(logo_laporan, 30, height - 60, width=40, height=40, preserveAspectRatio=True, mask='auto')

    # Header teks
    c.setFont("Helvetica-Bold", 16)
    c.drawString(80, height - 35, "Laporan Akhir KTP Digital")
    c.setFont("Helvetica", 10)
    c.drawString(80, height - 55, "Mobile Application Development")
    c.setFont("Helvetica", 10)
    c.drawString(30, height - 70, "-" * 157)

    # Header kolom
    c.setFont("Helvetica-Bold", 10)
    y = height - 100
    column_positions = [35, 70, 200, 300, 450, 550]
    headers = ["No.", "NIK", "Nama", "Barkode", "Verifikasi"]

    for i, header in enumerate(headers):
        c.drawString(column_positions[i], y, header)

    # Gambar border untuk header
    c.setStrokeColorRGB(0, 0, 0)
    c.setLineWidth(0.5)
    c.rect(30, y - 5, 520, 20)

    # Isi data
    c.setFont("Helvetica", 10)
    y -= 20
    styles = getSampleStyleSheet()
    wrap_style = styles["Normal"]

    for i, row in enumerate(data_orang, start=1):
        max_height = y

        # Fungsi untuk membungkus teks dan menggambar baris
        def draw_wrapped_text(text, x, y, width):
            if not isinstance(text, str):
                text = str(text)
            para = Paragraph(text, wrap_style)
            para_width, para_height = para.wrap(width, y)
            para.drawOn(c, x, y - para_height)
            return y - para_height - 5

        y_temp = draw_wrapped_text(str(i), column_positions[0], y, 40)
        y_temp = draw_wrapped_text(row['nik'], column_positions[1], y, 120)
        y_temp = draw_wrapped_text(row['nama'], column_positions[2], y, 80)
        y_temp = draw_wrapped_text(row['kode_barkode'], column_positions[3], y, 120)
        y_temp = draw_wrapped_text(row['status_verifikasi'], column_positions[4], y, 100)

        max_height = min(max_height, y_temp)
        c.rect(30, max_height - 5, 520, y - max_height + 20)

        y = max_height - 20
        if y < 50:
            c.showPage()
            y = height - 50
            for i, header in enumerate(headers):
                c.drawString(column_positions[i], y, header)
            c.rect(30, y - 5, 520, 20)
            y -= 20

    c.save()
    return pdf_file


# Halaman kelola laporan
def form_kelola_laporan(page: Page):
    renew_koneksi_db()

    # Fungsi untuk mencetak data ke preview PDF
    def preview_data(e=None):
        data_orang = ambil_data_penduduk()
        rows = []
        for i, row in enumerate(data_orang, start=1):
            rows.append(
                DataRow(cells=[
                    DataCell(Text(str(i))),
                    DataCell(Text(row['nik'])),
                    DataCell(Text(row['nama'])),
                    DataCell(Text(row['kode_barkode'])),
                    DataCell(Text(row['status_verifikasi']))
                ])
            )
        preview_table.rows = rows
        page.update()

    # Fungsi untuk membersihkan preview
    def bersihkan_preview(e=None):
        preview_table.rows = []
        page.update()

    # Fungsi untuk membuka pratinjau PDF
    def pratinjau_pdf(e=None):
        data_orang = ambil_data_penduduk()
        pdf_file = buat_pdf_pratinjau(data_orang)
        webbrowser.open("file://" + os.path.abspath(pdf_file))

    # Membuat bagian kiri dengan tombol cetak dan pratinjau
    form_kiri = Container(
        content=Column(
            controls=[
                ElevatedButton(
                    "Preview Data Laporan",
                    icon=icons.PREVIEW,
                    bgcolor=colors.BLUE_500, 
                    color=colors.WHITE,
                    on_click=preview_data
                ),
                ElevatedButton(
                    "Bersihkan Preview",
                    icon=icons.CLEAR,
                    bgcolor=colors.BLUE_500,
                    color=colors.WHITE,
                    on_click=bersihkan_preview
                ),
                ElevatedButton(
                    "Cetak PDF",
                    icon=icons.PRINT,
                    bgcolor=colors.BLUE_500,
                    color=colors.WHITE,
                    on_click=pratinjau_pdf
                )
            ],
            alignment=MainAxisAlignment.START
        ),
        width=300,
        border_radius=20,
        border=border.all(color=colors.GREY_900, width=0.5),
        padding=20,
    )

    # Membuat tabel preview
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
                Text("Preview Cetak Data", size=20, weight="bold"),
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
                        Icon(name=icons.DATA_EXPLORATION_ROUNDED, size=50, color=colors.BLUE_400),
                        Text("Kelola Laporan", size=30, weight="bold")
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

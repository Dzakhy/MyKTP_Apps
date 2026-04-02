from flet import *
import mysql.connector
import matplotlib
import matplotlib.pyplot as plt
from io import BytesIO
import base64

# Gunakan backend non-interaktif
matplotlib.use('Agg')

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
        cursor = koneksi_db.cursor()
        print("Koneksi database berhasil diperbarui!")
    except mysql.connector.Error as err:
        print(f"Terjadi kesalahan koneksi database: {err}")

# Fungsi hitung data
def hitung_data(query):
    cursor.execute(query)
    result = cursor.fetchone()
    return result[0]

# Fungsi membuat kartu
def create_card(title, count, bgcolor):
    return Card(
        content=Container(
            content=Column([
                Icon(name=icons.INFO_ROUNDED, size=30, color=colors.GREY_900),
                Text(f"{count} data", size=35, weight="bold"),
                Text(title, size=12),
            ], alignment=MainAxisAlignment.CENTER),
            padding=10,
            bgcolor=bgcolor,
            width=250,
            height=150,
            border_radius=15,
            border=border.all(color=colors.GREY_900, width=0.5)
        ),
        elevation=3
    )

# Fungsi membuat piechart
def create_piechart(data, labels):
    plt.figure(figsize=(5, 5))
    plt.pie(data, labels=labels, autopct='%1.1f%%', startangle=140)
    plt.axis('equal')  # Membuat piechart menjadi lingkaran
    buffer = BytesIO()
    plt.savefig(buffer, format='png')
    buffer.seek(0)
    return buffer

# Fungsi membuat bar chart
def create_bar_chart(data, labels, colors):
    plt.figure(figsize=(5, 5))
    plt.bar(labels, data, color=colors)
    plt.xlabel("Kategori")
    plt.ylabel("Jumlah")
    plt.title("Diagram Bar")
    buffer = BytesIO()
    plt.savefig(buffer, format='png')
    buffer.seek(0)
    return buffer

# Halaman Beranda
def form_beranda(page: Page):
    renew_koneksi_db()

    # Mengambil jumlah data dari database
    penduduk_count = hitung_data("SELECT COUNT(*) FROM penduduk")
    barkode_count = hitung_data("SELECT COUNT(*) FROM barkode")
    petugas_count = hitung_data("SELECT COUNT(*) FROM petugas")
    verifikasi_count = hitung_data("SELECT COUNT(*) FROM verifikasi")
    user_count = hitung_data("SELECT COUNT(*) FROM user")

    # Data untuk diagram
    chart_data = [penduduk_count, barkode_count, petugas_count, verifikasi_count, user_count]
    chart_labels = ["Penduduk", "Barkode", "Petugas", "Verifikasi", "User"]
    chart_colors = ['red', 'green', 'blue', 'orange', 'purple']
    
    # Data untuk piechart
    pie_data = [penduduk_count, barkode_count, petugas_count, verifikasi_count, user_count]
    pie_labels = ["Penduduk", "Barkode", "Petugas", "Verifikasi", "User"]

    # Membuat piechart
    pie_buffer = create_piechart(pie_data, pie_labels)
    encoded_image = base64.b64encode(pie_buffer.getvalue()).decode('utf-8')

     # Membuat bar chart
    bar_buffer = create_bar_chart(chart_data, chart_labels, chart_colors)
    encoded_bar_image = base64.b64encode(bar_buffer.getvalue()).decode('utf-8')

    # Data kartu
    cards_data = [
        ("Data Penduduk", penduduk_count, colors.RED_100),
        ("Kode Barkode", barkode_count, colors.GREEN_100),
        ("Data Petugas", petugas_count, colors.GREEN_100),
        ("Status Verifikasi", verifikasi_count, colors.BLUE_100),
        ("User atau Pengguna", user_count, colors.PURPLE_100),
    ]
    rows = []
    for i in range(0, len(cards_data), 4):
        row_cards = [
            create_card(title, count, bgcolor)
            for title, count, bgcolor in cards_data[i:i+4]
        ]
        rows.append(Row(row_cards, alignment=MainAxisAlignment.START, spacing=10))

    # Layout utama
    return Container(
        content=Column([
            # Header
            Row([
                Icon(name=icons.HOME_ROUNDED, size=50, color=colors.BLUE_400),
                Text("Beranda", size=30, weight="bold")
            ], alignment=MainAxisAlignment.CENTER),

            # Baris-baris kartu
            *rows,  # Tambahkan semua baris ke dalam kolom utama

        # Diagram (Pie dan Bar Chart) di tengah halaman
            Container(
                content=Row([
                    Container(
                        content=Image(src_base64=encoded_bar_image),
                        width=300,
                        height=300,
                    ),
                    Container(
                        content=Image(src_base64=encoded_image),
                        width=300,
                        height=300,
                    ),
                ], alignment=MainAxisAlignment.CENTER, spacing=20),
                alignment=alignment.center,  # Pusatkan container ini
                padding=20,
            ),

            # Footer
            Row([
                Icon(name=icons.COPYRIGHT_ROUNDED, size=14),
                Text("Mobile Application Development", size=14, weight="bold"),
                Text(" - ", size=14, weight="bold"),
                Text("Zaki Maulana Iskhak 202153143", size=14),
            ], alignment=MainAxisAlignment.CENTER),
        ], spacing=20),  # Jarak antar elemen di kolom utama
        expand=True  # Kontainer auto resize mengikuti konten
    )

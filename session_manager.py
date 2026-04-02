# Kamus sesi global
session = {}

def set_session(user):
    """Menetapkan sesi pengguna."""
    session["user"] = user["username"]
    session["hak_akses"] = user["hak_akses"]

def get_session():
    """Mengambil sesi pengguna saat ini."""
    return session.get("user"), session.get("hak_akses")

def clear_session():
    """Menghapus sesi."""
    session.clear()
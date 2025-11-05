import os
from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

# Tentukan path absolut untuk file database
# Ini memastikan database (users.db) akan dibuat di folder yang sama dengan app.py
basedir = os.path.abspath(os.path.dirname(__file__))

# Inisialisasi aplikasi Flask
app = Flask(__name__)

# ==================================
# KONFIGURASI DATABASE (SQLAlchemy)
# ==================================
# Kita gunakan SQLite, database berbasis file
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'users.db')
# Nonaktifkan fitur modifikasi (track modifications) SQLAlchemy untuk menghemat memori
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Inisialisasi ekstensi SQLAlchemy dengan aplikasi Flask kita
db = SQLAlchemy(app)


# ==================================
# MODEL (Definisi Tabel Database)
# ==================================
# Ini adalah "Model" Anda.
# Class User ini akan diterjemahkan oleh SQLAlchemy menjadi tabel 'user'.
class User(db.Model):
    # Kolom 'id' sebagai Primary Key
    id = db.Column(db.Integer, primary_key=True)
    
    # Kolom 'name' (String maks 100 karakter, tidak boleh kosong)
    name = db.Column(db.String(100), nullable=False)
    
    # Kolom 'email' (String maks 100 karakter, harus unik, tidak boleh kosong)
    email = db.Column(db.String(100), unique=True, nullable=False)

    # Representasi string untuk objek User (opsional, tapi bagus untuk debugging)
    def __repr__(self):
        return f'<User {self.name}>'

# Perintah untuk membuat tabel di database
# Ini perlu dijalankan dalam 'application context'
with app.app_context():
    # db.create_all() akan membuat tabel jika belum ada
    db.create_all()


# ==================================
# CONTROLLER (Logika Rute / Routes)
# ==================================

# ----- READ (R) - TAMPILKAN SEMUA -----
# Rute untuk halaman utama ('/')
@app.route('/')
def index():
    # Ambil semua data pengguna dari tabel User, diurutkan berdasarkan ID
    users = User.query.all()
    # Kirim data 'users' ke template 'index.html' untuk ditampilkan
    return render_template('index.html', users=users)

# ----- CREATE (C) - TAMBAH DATA -----
# Rute untuk '/create', menerima metode GET (menampilkan form) dan POST (mengirim data)
@app.route('/create', methods=['GET', 'POST'])
def create():
    # Jika metode request adalah POST (pengguna mengirim form)
    if request.method == 'POST':
        # 1. Ambil data dari form
        name = request.form['name']
        email = request.form['email']
        
        # 2. Buat objek User baru dengan data tersebut
        new_user = User(name=name, email=email)
        
        # 3. Simpan ke database
        try:
            db.session.add(new_user)  # Tambahkan objek ke sesi
            db.session.commit()       # Simpan perubahan ke database
            # 4. Redirect kembali ke halaman utama
            return redirect(url_for('index'))
        except Exception as e:
            # (Penanganan error sederhana jika email duplikat atau error lain)
            print(f"Error: {e}")
            return "Terjadi error saat menambah pengguna (mungkin email sudah ada?)"
    
    # Jika metode request adalah GET, tampilkan form tambah data
    return render_template('create.html')

# ----- UPDATE (U) - EDIT DATA -----
# Rute untuk '/update/1', '/update/2', dst.
@app.route('/update/<int:id>', methods=['GET', 'POST'])
def update(id):
    # Ambil data pengguna dari database berdasarkan ID
    # get_or_404 akan otomatis mengembalikan error 404 jika ID tidak ditemukan
    user = User.query.get_or_404(id)

    # Jika metode request adalah POST (pengguna mengirim form update)
    if request.method == 'POST':
        # 1. Update data pada objek 'user' dengan data baru dari form
        user.name = request.form['name']
        user.email = request.form['email']
        
        # 2. Commit perubahan ke database
        try:
            db.session.commit()
            # 3. Redirect kembali ke halaman utama
            return redirect(url_for('index'))
        except Exception as e:
            print(f"Error: {e}")
            return "Terjadi error saat mengupdate pengguna."

    # Jika metode request adalah GET, tampilkan form edit
    # Kirim data 'user' yang ada ke template
    return render_template('edit.html', user=user)

# ----- DELETE (D) - HAPUS DATA -----
# Rute untuk '/delete/1', dst. Hanya menerima metode POST.
@app.route('/delete/<int:id>', methods=['POST'])
def delete(id):
    # Ambil pengguna yang akan dihapus
    user_to_delete = User.query.get_or_404(id)
    
    try:
        # Hapus pengguna dari database
        db.session.delete(user_to_delete)
        db.session.commit()
        # Redirect kembali ke halaman utama
        return redirect(url_for('index'))
    except Exception as e:
        print(f"Error: {e}")
        return "Terjadi error saat menghapus pengguna."


# =ENTRY POINT APLIKASI
# Pastikan server hanya berjalan saat file ini dieksekusi langsung
if __name__ == '__main__':
    # Jalankan aplikasi Flask dalam mode debug
    app.run(debug=True)
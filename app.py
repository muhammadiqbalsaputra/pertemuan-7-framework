import os
from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

basedir = os.path.abspath(os.path.dirname(__file__))

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'barang.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class Barang(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nama = db.Column(db.String(100), nullable=False)
    harga = db.Column(db.Integer, nullable=False)
    
    def __repr__(self):
        return f'<Barang {self.nama}>'

with app.app_context():
    db.create_all()

@app.route('/')
def index():
    barangs = Barang.query.all()
    return render_template('index.html', barangs=barangs)

@app.route('/barang/<int:id>')
def detail(id):
    barang = Barang.query.get_or_404(id)
    return render_template('detail.html', barang=barang)

@app.route('/create', methods=['GET', 'POST'])
def create():
    if request.method == 'POST':
        nama = request.form['nama']
        harga = request.form['harga']
        
        try:
            harga_int = int(harga)
        except ValueError:
            return "Error: Harga harus berupa angka."
            
        new_barang = Barang(nama=nama, harga=harga_int) 
        try:
            db.session.add(new_barang)  
            db.session.commit()       
            return redirect(url_for('index'))
        except Exception as e:
            print(f"Error: {e}")
            return "Terjadi error saat menambah barang."
    
    return render_template('create.html')

@app.route('/update/<int:id>', methods=['GET', 'POST'])
def update(id):
    barang = Barang.query.get_or_404(id)
    
    if request.method == 'POST':
        barang.nama = request.form['nama']
        try:
            barang.harga = int(request.form['harga'])
        except ValueError:
            return "Error: Harga harus berupa angka."
            
        try:
            db.session.commit()
            return redirect(url_for('index'))
        except Exception as e:
            print(f"Error: {e}")
            return "Terjadi error saat mengupdate barang."

    return render_template('edit.html', barang=barang)

@app.route('/delete/<int:id>', methods=['POST'])
def delete(id):
    barang_to_delete = Barang.query.get_or_404(id)
    
    try:
        db.session.delete(barang_to_delete)
        db.session.commit()
        return redirect(url_for('index'))
    except Exception as e:
        print(f"Error: {e}")
        return "Terjadi error saat menghapus barang."
    
if __name__ == '__main__':
    app.run(debug=True)
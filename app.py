from flask import Flask, render_template, request, redirect, url_for, flash
import pymysql # <-- Perubahan utama: Mengimpor PyMySQL
from pymysql import cursors # Mengimpor cursors untuk DictCursor

app = Flask(__name__)
app.secret_key = '123'

# --- Konfigurasi PyMySQL ---
# Tetap menggunakan struktur dictionary yang sama
db_config = {
    'host': '127.0.0.1',
    'user': 'root', 
    'password': 'root',
    'database': 'crud'
}

def get_db_connection():
    """Membuat dan mengembalikan objek koneksi database menggunakan PyMySQL."""
    # PyMySQL.connect menggunakan parameter yang sama
    return pymysql.connect(**db_config)

# --- READ: Halaman Utama (Menampilkan Data) ---
@app.route('/')
def Index():
    conn = None
    cursor = None
    products = []
    try:
        conn = get_db_connection()
        # Menggunakan DictCursor PyMySQL untuk mendapatkan hasil sebagai dictionary
        # Ini setara dengan cursor(dictionary=True) di mysql.connector
        cursor = conn.cursor(cursors.DictCursor) 
        cursor.execute("SELECT * FROM products ORDER BY id DESC")
        products = cursor.fetchall()
        
    # <-- Perubahan: Mengubah penanganan error ke pymysql.Error
    except pymysql.Error as err: 
        flash(f'Error koneksi database: {err}', 'danger')
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

    # Render index.html dengan data produk
    return render_template('index.html', products=products)

# --- CREATE: Menambah Produk Baru ---
@app.route('/add_product', methods=['POST'])
def add_product():
    conn = None
    cursor = None
    if request.method == 'POST':
        name = request.form['name']
        try:
            price = float(request.form['price'])
        except ValueError:
            flash('Harga harus berupa angka yang valid!', 'danger')
            return redirect(url_for('Index'))

        if not name:
            flash('Nama produk tidak boleh kosong!', 'danger')
            return redirect(url_for('Index'))

        try:
            conn = get_db_connection()
            # Gunakan kursor default untuk operasi CUD (tidak perlu DictCursor)
            cursor = conn.cursor() 
            sql = "INSERT INTO products (name, price) VALUES (%s, %s)"
            cursor.execute(sql, (name, price))
            conn.commit()

            flash('Produk berhasil ditambahkan!', 'success')
        # <-- Perubahan: Mengubah penanganan error ke pymysql.Error
        except pymysql.Error as err: 
            flash(f'Gagal menambahkan produk: {err}', 'danger')
            if conn: conn.rollback()
        finally:
            if cursor: cursor.close()
            if conn: conn.close()
            
    return redirect(url_for('Index'))

# --- UPDATE: Mengubah Produk ---
@app.route('/update/<int:id>', methods=['POST'])
def update(id):
    conn = None
    cursor = None
    if request.method == 'POST':
        name = request.form['name']
        try:
            price = float(request.form['price'])
        except ValueError:
            flash('Harga harus berupa angka yang valid!', 'danger')
            return redirect(url_for('Index'))

        if not name:
            flash('Nama produk tidak boleh kosong!', 'danger')
            return redirect(url_for('Index'))

        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            sql = "UPDATE products SET name = %s, price = %s WHERE id = %s"
            cursor.execute(sql, (name, price, id))
            conn.commit()
            
            flash('Produk berhasil diperbarui!', 'success')
        # <-- Perubahan: Mengubah penanganan error ke pymysql.Error
        except pymysql.Error as err: 
            flash(f'Gagal memperbarui produk: {err}', 'danger')
            if conn: conn.rollback()
        finally:
            if cursor: cursor.close()
            if conn: conn.close()
            
    return redirect(url_for('Index'))

# --- DELETE: Menghapus Produk ---
@app.route('/delete/<int:id>', methods=['POST'])
def delete(id):
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        sql = "DELETE FROM products WHERE id = %s"
        cursor.execute(sql, (id,))
        conn.commit()
        
        flash('Produk berhasil dihapus!', 'warning')
    # <-- Perubahan: Mengubah penanganan error ke pymysql.Error
    except pymysql.Error as err: 
        flash(f'Gagal menghapus produk: {err}', 'danger')
        if conn: conn.rollback()
    finally:
        if cursor: cursor.close()
        if conn: conn.close()
            
    return redirect(url_for('Index'))

if __name__ == '__main__':
    app.run(debug=True)
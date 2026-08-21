from flask import Flask, render_template, request, redirect, url_for, flash
from flask_bcrypt import Bcrypt
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
import mysql.connector

app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Ganti dengan kunci rahasia Anda
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# Koneksi ke database
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",  # Default MySQL user
        password="",  # Kosong untuk XAMPP
        database="miekir"
    )

# Model User
class User(UserMixin):
    def __init__(self, id, username, role):
        self.id = id
        self.username = username
        self.role = role

# Fungsi untuk memuat user berdasarkan ID
@login_manager.user_loader
def load_user(user_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM users WHERE id = %s', (user_id,))
    user = cursor.fetchone()
    conn.close()
    if user:
        return User(user['id'], user['username'], user['role'])
    return None

# Route untuk login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute('SELECT * FROM users WHERE username = %s', (username,))
        user = cursor.fetchone()
        conn.close()

        if user and bcrypt.check_password_hash(user['password_hash'], password):
            login_user(User(user['id'], user['username'], user['role']))
            flash('Login berhasil!', 'success')
            if user['role'] == 'admin':
                return redirect(url_for('admin_dashboard'))
            else:
                return redirect(url_for('user_dashboard'))
        else:
            flash('Username atau password salah!', 'danger')

    return render_template('login.html')

# Route untuk registrasi
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        role = request.form.get('role', 'user')  # Default role adalah 'user'
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')

        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                'INSERT INTO users (username, password_hash, role) VALUES (%s, %s, %s)',
                (username, hashed_password, role)
            )
            conn.commit()
            flash('Akun berhasil dibuat! Silakan login.', 'success')
            return redirect(url_for('login'))
        except mysql.connector.IntegrityError:
            flash('Username sudah terdaftar!', 'danger')
        finally:
            conn.close()

    return render_template('register.html')

# Route untuk dashboard admin
@app.route('/admin_dashboard')
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        flash('Anda tidak memiliki akses ke halaman ini!', 'danger')
        return redirect(url_for('user_dashboard'))
    return render_template('admin_dashboard.html')

# Route untuk dashboard user
@app.route('/user_dashboard')
@login_required
def user_dashboard():
    return render_template('user_dashboard.html')

@app.route('/food')
@login_required
def food():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM food')
    foods = cursor.fetchall()
    conn.close()
    return render_template('food.html', foods=foods)

@app.route('/drink')
@login_required
def drink():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM drink')
    drinks = cursor.fetchall()
    conn.close()
    return render_template('drink.html', drinks=drinks)

# Route untuk logout
@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Anda telah logout.', 'info')
    return redirect(url_for('login'))

@app.route('/food_admin')
@login_required
def food_admin():
    if current_user.role != 'admin':
        flash('Anda tidak memiliki akses ke halaman ini!', 'danger')
        return redirect(url_for('user_dashboard'))
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM food')
    foods = cursor.fetchall()
    conn.close()
    return render_template('food_admin.html', foods=foods)

@app.route('/drink_admin')
@login_required
def drink_admin():
    if current_user.role != 'admin':
        flash('Anda tidak memiliki akses ke halaman ini!', 'danger')
        return redirect(url_for('user_dashboard'))
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM drink')
    drinks = cursor.fetchall()
    conn.close()
    return render_template('drink_admin.html', drinks=drinks)

@app.route('/edit_food/<int:id>', methods=('GET', 'POST'))
def edit_food(id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM food WHERE id = %s', (id,))
    foods = cursor.fetchone()

    if request.method == 'POST':
        name = request.form['name']
        price = request.form['price']
        image = request.form['image']
        
        cursor.execute('UPDATE food SET name = %s, price = %s, image = %s WHERE id = %s', (name, price, image, id))
        conn.commit()
        conn.close()
        return redirect(url_for('food_admin'))
    conn.close()
    return render_template('edit_food.html', foods=foods)

@app.route('/edit_drink/<int:id>', methods=('GET', 'POST'))
def edit_drink(id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM drink WHERE id = %s', (id,))
    drinks = cursor.fetchone()

    if request.method == 'POST':
        name = request.form['name']
        price = request.form['price']
        image = request.form['image']
        
        cursor.execute('UPDATE drink SET name = %s, price = %s, image = %s WHERE id = %s', (name, price, image, id))
        conn.commit()
        conn.close()
        return redirect(url_for('drink_admin'))
    conn.close()
    return render_template('edit_drink.html', drinks=drinks)

@app.route('/delete_food/<int:id>', methods=('POST',))
def delete_food(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM food WHERE id = %s', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('food_admin'))

@app.route('/delete_drink/<int:id>', methods=('POST',))
def delete_drink(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM drink WHERE id = %s', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('drink_admin'))

@app.route('/add_food', methods=('GET', 'POST'))
def add_food():
    if request.method == 'POST':
        name = request.form['name']
        price = request.form['price']
        image = request.form['image']

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('INSERT INTO food (name, price, image) VALUES (%s, %s, %s)', (name, price, image))
        conn.commit()
        conn.close()
        return redirect(url_for('food_admin'))

    return render_template('add_food.html')

@app.route('/add_drink', methods=('GET', 'POST'))
def add_drink():
    if request.method == 'POST':
        name = request.form['name']
        price = request.form['price']
        image = request.form['image']

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('INSERT INTO drink (name, price, image) VALUES (%s, %s, %s)', (name, price, image))
        conn.commit()
        conn.close()
        return redirect(url_for('drink_admin'))

    return render_template('add_drink.html')


    

if __name__ == '__main__':
    app.run(debug=True)

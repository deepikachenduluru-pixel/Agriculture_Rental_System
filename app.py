from flask import Flask, render_template, request, redirect, session
from datetime import datetime, timedelta
import sqlite3

app = Flask(__name__)
app.secret_key = 'secret123'

# ---------------- DATABASE ----------------
def init_db():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT
    )
    ''')

    c.execute('''
CREATE TABLE IF NOT EXISTS equipment (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    category TEXT,
    rent_cost INTEGER,
    status TEXT
)
''')
    
    c.execute("UPDATE equipment SET status='Available' WHERE status IS NULL OR status=''")

    
    c.execute('''
CREATE TABLE IF NOT EXISTS rentals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    equipment_name TEXT,
    days INTEGER,
    total_cost INTEGER,
    rent_date TEXT
)
''')


    conn.commit()
    conn.close()

init_db()

# ---------------- LOGIN ----------------
@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('database.db')
        c = conn.cursor()

        # Admin
        if username == 'admin' and password == 'admin':
            session['user'] = username
            session['role'] = 'admin'
            return redirect('/dashboard')

        # User
        c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = c.fetchone()

        if user:
            session['user'] = username
            session['role'] = 'user'
            return redirect('/user_dashboard')
        else:
            return "Invalid Login"

    return render_template('login.html')

# ---------------- REGISTER ----------------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('database.db')
        c = conn.cursor()

        try:
            c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
            conn.commit()
        except:
            return "User already exists"

        conn.close()
        return redirect('/')

    return render_template('register.html')

# ---------------- DASHBOARDS ----------------
@app.route('/dashboard')
def dashboard():
    if session.get('role') != 'admin':
        return redirect('/login')
    return render_template('dashboard.html')

@app.route('/user_dashboard')

def user_dashboard():

    if session.get('role') != 'user':
        return redirect('/login')
    
    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    username = session['user']

    # Fetch rentals
    c.execute("SELECT equipment_name, days FROM rentals WHERE username=?", (username,))
    rentals = c.fetchall()

    conn.close()

    return render_template('user_dashboard.html', rentals=rentals)

# ---------------- ADD EQUIPMENT ----------------
@app.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        name = request.form['name']
        category = request.form['category']
        rent_cost = request.form['rent_cost']

        conn = sqlite3.connect('database.db')
        c = conn.cursor()

        c.execute("""
INSERT INTO equipment (name, category, rent_cost, status)
VALUES (?, ?, ?, 'Available')
""", (name, category, rent_cost))

        conn.commit()
        conn.close()

        return redirect('/view')

    return render_template('add_equipment.html')


# ---------------- VIEW EQUIPMENT ----------------

@app.route('/view')
def view():
    if 'user' not in session:
        return redirect('/login')
    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    # Get rentals
    c.execute("SELECT id, days, rent_date FROM rentals")
    rentals = c.fetchall()

    for r in rentals:
        equipment_id = r[0]
        days = r[1]
        rent_date = datetime.strptime(r[2], "%Y-%m-%d")

        # Check expiry
        if datetime.now() >= rent_date + timedelta(days=days):
            c.execute("UPDATE equipment SET status='Available' WHERE id=?", (equipment_id,))

    conn.commit()

    # Fetch equipment
    c.execute("SELECT * FROM equipment")
    data = c.fetchall()

    conn.close()
    return render_template('view_equipment.html', data=data)

#---------------------------------
from datetime import datetime

@app.route('/rent_form/<int:id>', methods=['GET', 'POST'])
def rent_form(id):

    if session.get('role') != 'user':
        return redirect('/login')

    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    # Get equipment details
    c.execute("SELECT name, rent_cost FROM equipment WHERE id=?", (id,))
    item = c.fetchone()

    if request.method == 'POST':
        days = int(request.form['days'])
        username = session['user']

        from datetime import datetime

        # ✅ Calculate total cost
        total_cost = item[1] * days

        # ✅ Save into rentals
        c.execute("""
        INSERT INTO rentals (username, equipment_name, days, total_cost, rent_date)
        VALUES (?, ?, ?, ?, ?)
        """, (username, item[0], days, total_cost, datetime.now().strftime("%Y-%m-%d")))

        # Update status
        c.execute("UPDATE equipment SET status='Rented' WHERE id=?", (id,))

        conn.commit()
        conn.close()

        return redirect('/my_rentals')

    conn.close()
    return render_template('rent_form.html', item=item)

#--------------------------
@app.route('/delete/<int:id>')
def delete(id):
    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute("DELETE FROM equipment WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect('/view')


# -----------------------
@app.route('/rentals')
def rentals():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute("SELECT * FROM rentals")
    data = c.fetchall()

    conn.close()
    return render_template('rentals.html', data=data)

@app.route('/my_rentals')
def my_rentals():

    if session.get('role') != 'user':
        return redirect('/login')

    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    username = session['user']

    c.execute("SELECT * FROM rentals WHERE username=?", (username,))
    data = c.fetchall()

    conn.close()

    return render_template('my_rentals.html', data=data)

# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

# ---------------- RUN ----------------
import webbrowser

if __name__ == "__main__":
    webbrowser.open("http://127.0.0.1:5000")
    app.run(debug=True)
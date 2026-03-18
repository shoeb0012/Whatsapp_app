from flask import Flask, render_template, request, redirect, session
from flask_socketio import SocketIO, send
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = "secret123"
socketio = SocketIO(app)

# ---------- DATABASE ----------
def init_db():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("""CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS messages(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        sender TEXT,
        message TEXT,
        time TEXT
    )""")

    conn.commit()
    conn.close()

init_db()

# ---------- ROUTES ----------
@app.route('/')
def home():
    if 'user' in session:
        return redirect('/chat')
    return redirect('/login')

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        user = request.form['username']
        pwd = request.form['password']

        conn = sqlite3.connect("database.db")
        c = conn.cursor()
        c.execute("INSERT INTO users(username,password) VALUES (?,?)",(user,pwd))
        conn.commit()
        conn.close()

        return redirect('/login')

    return render_template('register.html')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        user = request.form['username']
        pwd = request.form['password']

        conn = sqlite3.connect("database.db")
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?",(user,pwd))
        result = c.fetchone()
        conn.close()

        if result:
            session['user'] = user
            return redirect('/chat')

    return render_template('login.html')

@app.route('/chat')
def chat():
    if 'user' not in session:
        return redirect('/login')
    return render_template('chat.html', user=session['user'])

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/login')

# ---------- SOCKET ----------
@socketio.on('message')
def handle_message(data):
    user = session.get('user')
    time = datetime.now().strftime("%H:%M")

    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("INSERT INTO messages(sender,message,time) VALUES (?,?,?)",
              (user,data,time))
    conn.commit()
    conn.close()

    send({'user': user, 'msg': data, 'time': time}, broadcast=True)

# ---------- RUN ----------
if __name__ == '__main__':
    socketio.run(app, debug=True)
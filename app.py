from flask import Flask, render_template, request, jsonify, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secretkey"
def init_db():
    conn = sqlite3.connect('notes.db')
    cursor = conn.cursor()

    # Notes table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT NOT NULL
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            password TEXT
        )
    ''')
    cursor.execute("SELECT * FROM users WHERE username='admin'")

    if cursor.fetchone() is None:
        cursor.execute(
            "INSERT INTO users (username,password) VALUES (?,?)",
            ('admin', 'admin123')
        )

    conn.commit()
    conn.close()

init_db()
@app.route('/', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('notes.db')
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, password)
        )

        user = cursor.fetchone()

        conn.close()

        if user:
            session['user'] = username
            return redirect('/home')

    return render_template('login.html')
@app.route('/home')
def home():

    if 'user' not in session:
        return redirect('/')

    return render_template('index.html')

# ADD NOTE
@app.route('/add_note', methods=['POST'])
def add_note():

    data = request.get_json()

    note = data['note']

    conn = sqlite3.connect('notes.db')
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO notes(content) VALUES(?)",
        (note,)
    )

    conn.commit()
    conn.close()

    return jsonify({"message": "Note added"})


@app.route('/get_notes')
def get_notes():

    conn = sqlite3.connect('notes.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM notes ORDER BY id DESC")

    notes = cursor.fetchall()

    conn.close()

    notes_list = []

    for note in notes:
        notes_list.append({
            "id": note[0],
            "content": note[1]
        })

    return jsonify(notes_list)

# DELETE NOTE
@app.route('/delete_note/<int:id>', methods=['DELETE'])
def delete_note(id):

    conn = sqlite3.connect('notes.db')
    cursor = conn.cursor()

    cursor.execute("DELETE FROM notes WHERE id=?", (id,))

    conn.commit()
    conn.close()

    return jsonify({"message": "Deleted"})

# EDIT NOTE
@app.route('/edit_note/<int:id>', methods=['PUT'])
def edit_note(id):

    data = request.get_json()

    updated_note = data['note']

    conn = sqlite3.connect('notes.db')
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE notes SET content=? WHERE id=?",
        (updated_note, id)
    )

    conn.commit()
    conn.close()

    return jsonify({"message": "Updated"})
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)
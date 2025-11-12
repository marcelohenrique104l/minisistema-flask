from flask import Flask, render_template, request, redirect, url_for, flash, g, session
import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'database.sqlite3')

app = Flask(__name__)
app.secret_key = 'troque_esta_chave_para_uma_secreta'

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DB_PATH)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def init_db():
    if not os.path.exists(DB_PATH):
        with app.app_context():
            db = get_db()
            with open(os.path.join(BASE_DIR, 'schema.sql'), 'r') as f:
                db.executescript(f.read())

@app.route('/')
def index():
    db = get_db()
    cur = db.execute('SELECT * FROM items ORDER BY created_at DESC')
    items = cur.fetchall()
    return render_template('index.html', items=items)

@app.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        title = request.form['title'].strip()
        description = request.form['description'].strip()
        if not title:
            flash('Título é obrigatório.', 'danger')
            return redirect(url_for('add'))
        db = get_db()
        db.execute('INSERT INTO items (title, description) VALUES (?, ?)', (title, description))
        db.commit()
        flash('Item adicionado com sucesso.', 'success')
        return redirect(url_for('index'))
    return render_template('add.html')

@app.route('/edit/<int:item_id>', methods=['GET', 'POST'])
def edit(item_id):
    db = get_db()
    cur = db.execute('SELECT * FROM items WHERE id = ?', (item_id,))
    item = cur.fetchone()
    if not item:
        flash('Item não encontrado.', 'danger')
        return redirect(url_for('index'))
    if request.method == 'POST':
        title = request.form['title'].strip()
        description = request.form['description'].strip()
        if not title:
            flash('Título é obrigatório.', 'danger')
            return redirect(url_for('edit', item_id=item_id))
        db.execute('UPDATE items SET title = ?, description = ? WHERE id = ?', (title, description, item_id))
        db.commit()
        flash('Item atualizado.', 'success')
        return redirect(url_for('index'))
    return render_template('edit.html', item=item)

@app.route('/delete/<int:item_id>', methods=['POST'])
def delete(item_id):
    db = get_db()
    db.execute('DELETE FROM items WHERE id = ?', (item_id,))
    db.commit()
    flash('Item removido.', 'success')
    return redirect(url_for('index'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username == 'admin' and password == '1234':
            session['user'] = username
            flash('Logado com sucesso.', 'success')
            return redirect(url_for('index'))
        flash('Credenciais inválidas.', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    flash('Desconectado.', 'info')
    return redirect(url_for('index'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)

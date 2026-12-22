import os
import sqlite3
from flask import Flask, request, session, g, redirect, url_for, abort, \
    render_template, flash

app = Flask(__name__)  # create the application instance :)
app.config.from_object(__name__)  # load config from this file , flaskr.py

# Load default config and override config from an environment variable
# TODO use for db path http://flask.pocoo.org/docs/0.12/config/#instance-folders
app.config.update(dict(
    DATABASE=os.path.join(app.root_path, 'flaskr.db'),
    SECRET_KEY='development key',
    USERNAME='admin',
    PASSWORD='default'
))

MAX_COMMENT_LENGTH = 1000

# FLASKR_SETTINGS points to a config file
app.config.from_envvar('FLASKR_SETTINGS', silent=True)


def init_db():
    db = get_db()
    with app.open_resource('schema.sql', mode='r') as f:
        db.cursor().executescript(f.read())
    db.commit()


@app.cli.command('initdb')
def initdb_command():
    """Initializes the database."""
    init_db()
    print('Initialized the database.')


def connect_db():
    """Connects to the specific database."""
    rv = sqlite3.connect(app.config['DATABASE'])
    rv.row_factory = sqlite3.Row
    return rv


def get_db():
    """Opens a new database connection if there is none yet for the
    current application context.
    """
    if not hasattr(g, 'sqlite_db'):
        g.sqlite_db = connect_db()
    return g.sqlite_db


@app.teardown_appcontext
def close_db(error):
    """Closes the database again at the end of the request."""
    if hasattr(g, 'sqlite_db'):
        g.sqlite_db.close()


@app.route('/')
def show_entries():
    db = get_db()
    cur = db.execute('SELECT id, title, text FROM entries ORDER BY id DESC')
    entries = cur.fetchall()
    return render_template('show_entries.html', entries=entries)


def get_comments(entry_id):
    """Returns the comments of an entry, oldest first."""
    cur = get_db().execute(
        'SELECT id, author, body, created_at FROM comments '
        'WHERE entry_id = ? ORDER BY created_at ASC, id ASC', [entry_id])
    return cur.fetchall()


@app.route('/entry/<int:entry_id>')
def show_entry(entry_id):
    entry = get_db().execute(
        'SELECT id, title, text FROM entries WHERE id = ?',
        [entry_id]).fetchone()
    if entry is None:
        abort(404)
    return render_template('show_entry.html', entry=entry,
                           comments=get_comments(entry_id))


@app.route('/entry/<int:entry_id>/comments', methods=['POST'])
def add_comment(entry_id):
    author = session.get('username')
    if not session.get('logged_in') or not author:
        abort(401)
    db = get_db()
    if db.execute('SELECT 1 FROM entries WHERE id = ?',
                  [entry_id]).fetchone() is None:
        abort(404)
    body = request.form.get('body', '').strip()
    if not body:
        flash('Comment cannot be empty')
    elif len(body) > MAX_COMMENT_LENGTH:
        flash('Comment cannot be longer than %d characters'
              % MAX_COMMENT_LENGTH)
    else:
        db.execute('INSERT INTO comments (entry_id, author, body) '
                   'VALUES (?, ?, ?)', [entry_id, author, body])
        db.commit()
        flash('Comment was successfully added')
    return redirect(url_for('show_entry', entry_id=entry_id))


@app.route('/entry/<int:entry_id>/comments/<int:comment_id>/delete',
           methods=['POST'])
def delete_comment(entry_id, comment_id):
    username = session.get('username')
    if not session.get('logged_in') or not username:
        abort(401)
    db = get_db()
    comment = db.execute(
        'SELECT author FROM comments WHERE id = ? AND entry_id = ?',
        [comment_id, entry_id]).fetchone()
    if comment is None:
        abort(404)
    if comment['author'] != username:
        abort(403)
    db.execute('DELETE FROM comments WHERE id = ?', [comment_id])
    db.commit()
    flash('Comment was deleted')
    return redirect(url_for('show_entry', entry_id=entry_id))


@app.route('/add', methods=['POST'])
def add_entry():
    if not session.get('logged_in'):
        abort(401)
    db = get_db()
    db.execute('INSERT INTO entries (title, text) VALUES (?, ?)',
               [request.form['title'], request.form['text']])
    db.commit()
    flash('New entry was successfully posted')
    return redirect(url_for('show_entries'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        if request.form['username'] != app.config['USERNAME']:
            error = 'Invalid username'
        elif request.form['password'] != app.config['PASSWORD']:
            error = 'Invalid password'
        else:
            session['logged_in'] = True
            session['username'] = request.form['username']
            flash('You were logged in')
            return redirect(url_for('show_entries'))
    return render_template('login.html', error=error)


@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    session.pop('username', None)
    flash('You were logged out')
    return redirect(url_for('show_entries'))

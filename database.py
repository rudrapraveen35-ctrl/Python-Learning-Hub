import sqlite3, re
from contextlib import contextmanager
from datetime import datetime
from config import DB_PATH, PASS_THRESHOLD
from utils.password import hash_password, verify_password
from modules.registry import ALL_MODULES, get_module

def now_iso():
    return datetime.now().isoformat(timespec='seconds')

@contextmanager
def connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys=ON')
    try:
        with conn:
            yield conn
    finally:
        conn.close()

def initialize():
    with connection() as c:
        c.executescript('''
        CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT UNIQUE COLLATE NOCASE NOT NULL, email TEXT UNIQUE COLLATE NOCASE NOT NULL, password_hash TEXT NOT NULL, role TEXT NOT NULL DEFAULT 'student', created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS progress(id INTEGER PRIMARY KEY, user_id INTEGER REFERENCES users(id), module_id INTEGER, topic_id INTEGER, completed INTEGER, updated_at TEXT, UNIQUE(user_id,module_id,topic_id));
        CREATE TABLE IF NOT EXISTS quiz_scores(id INTEGER PRIMARY KEY, user_id INTEGER REFERENCES users(id), module_id INTEGER, score INTEGER, total INTEGER, taken_at TEXT);
        CREATE TABLE IF NOT EXISTS certificates(id INTEGER PRIMARY KEY, user_id INTEGER REFERENCES users(id), module_id INTEGER, certificate_type TEXT, file_path TEXT, issued_at TEXT, UNIQUE(user_id,module_id));
        ''')
        for name, password, role in [('admin','Admin@123','admin'), ('student','Student@123','student')]:
            if not c.execute('SELECT 1 FROM users WHERE username=?',(name,)).fetchone():
                c.execute('INSERT INTO users(username,email,password_hash,role,created_at) VALUES(?,?,?,?,?)',(name,name+'@example.com',hash_password(password),role,now_iso()))

def register(username,email,password,confirm):
    username,email = username.strip(),email.strip()
    if not all((username,email,password,confirm)): raise ValueError('Please fill in all fields.')
    if not re.fullmatch(r'[A-Za-z0-9_.-]{1,40}',username): raise ValueError('Use 1-40 letters, digits, dots, underscores or hyphens for username.')
    if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email): raise ValueError('Enter a valid email address.')
    if len(password)<6: raise ValueError('Password must contain at least 6 characters.')
    if password!=confirm: raise ValueError('Passwords do not match.')
    try:
        with connection() as c:
            c.execute('INSERT INTO users(username,email,password_hash,created_at) VALUES(?,?,?,?)',(username,email,hash_password(password),now_iso()))
    except sqlite3.IntegrityError:
        raise ValueError('Username or email already exists.') from None

def login(identifier,password):
    with connection() as c:
        row=c.execute('SELECT * FROM users WHERE username=? OR email=?',(identifier.strip(),identifier.strip())).fetchone()
    if not row or not verify_password(password,row['password_hash']): raise ValueError('Incorrect username or password. Please try again.')
    return dict(row)

def mark_topic_complete(user_id,module_id,topic_id):
    if not 1<=topic_id<=len(get_module(module_id)['topics']): raise ValueError('Invalid topic.')
    with connection() as c:
        c.execute('''INSERT INTO progress(user_id,module_id,topic_id,completed,updated_at) VALUES(?,?,?,1,?) ON CONFLICT(user_id,module_id,topic_id) DO UPDATE SET completed=1,updated_at=excluded.updated_at''',(user_id,module_id,topic_id,now_iso()))

def get_completed_topic_ids(user_id,module_id):
    with connection() as c:
        return {r[0] for r in c.execute('SELECT topic_id FROM progress WHERE user_id=? AND module_id=? AND completed=1',(user_id,module_id))}

def save_quiz_score(user_id,module_id,score,total):
    if total<=0 or not 0<=score<=total: raise ValueError('Invalid score')
    with connection() as c:
        c.execute('INSERT INTO quiz_scores(user_id,module_id,score,total,taken_at) VALUES(?,?,?,?,?)',(user_id,module_id,score,total,now_iso()))

def get_best_quiz_score(user_id,module_id):
    with connection() as c:
        return c.execute('SELECT score,total,taken_at FROM quiz_scores WHERE user_id=? AND module_id=? ORDER BY 1.0*score/total DESC,id DESC LIMIT 1',(user_id,module_id)).fetchone()

def quiz_history(user_id):
    with connection() as c:
        return list(c.execute('SELECT * FROM quiz_scores WHERE user_id=? ORDER BY id DESC',(user_id,)))

def percent(score,total): return 100*score/total if total else 0

def is_module_eligible(user_id,module_id):
    best=get_best_quiz_score(user_id,module_id)
    return set(range(1,len(get_module(module_id)['topics'])+1)).issubset(get_completed_topic_ids(user_id,module_id)) and bool(best and percent(best[0],best[1])>=PASS_THRESHOLD)

def overall(user_id):
    return percent(sum(len(get_completed_topic_ids(user_id,m['id'])) for m in ALL_MODULES),sum(len(m['topics']) for m in ALL_MODULES))

def certificates(user_id):
    with connection() as c: return list(c.execute('SELECT * FROM certificates WHERE user_id=? ORDER BY module_id',(user_id,)))

def admin_rows():
    with connection() as c: users=list(c.execute("SELECT * FROM users WHERE role='student' ORDER BY username"))
    return [(u['username'],u['created_at'][:10],overall(u['id']),sum(bool((b:=get_best_quiz_score(u['id'],m['id'])) and percent(b[0],b[1])>=PASS_THRESHOLD) for m in ALL_MODULES),len(certificates(u['id'])),sum(r['module_id']==0 for r in certificates(u['id']))) for u in users]

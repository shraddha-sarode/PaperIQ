import sqlite3
import bcrypt

# Database create
def init_db():

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS history(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        filename TEXT,
        score TEXT
    )
    """)

    conn.commit()
    conn.close()


# Register User
def register_user(username,password):

    conn=sqlite3.connect("database.db")
    cursor=conn.cursor()

    hashed=bcrypt.hashpw(password.encode(),bcrypt.gensalt())

    try:
        cursor.execute(
            "INSERT INTO users(username,password) VALUES (?,?)",
            (username,hashed)
        )
        conn.commit()

        return True

    except:

        return False

    finally:
        conn.close()


# Login
def login_user(username,password):

    conn=sqlite3.connect("database.db")
    cursor=conn.cursor()

    cursor.execute(
        "SELECT password FROM users WHERE username=?",
        (username,)
    )

    result=cursor.fetchone()

    conn.close()

    if result:

        stored=result[0]

        if bcrypt.checkpw(password.encode(),stored):

            return True

    return False


# Save Analysis History
def save_history(username,filename,score):

    conn=sqlite3.connect("database.db")
    cursor=conn.cursor()

    cursor.execute(

        "INSERT INTO history(username,filename,score) VALUES (?,?,?)",

        (username,filename,score)

    )

    conn.commit()
    conn.close()


# Fetch History
def get_history(username):

    conn=sqlite3.connect("database.db")
    cursor=conn.cursor()

    cursor.execute(

        "SELECT filename,score FROM history WHERE username=?",

        (username,)
    )

    data=cursor.fetchall()

    conn.close()

    return data
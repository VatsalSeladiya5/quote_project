from flask import Flask, render_template, redirect
from flask_cors import CORS
import sqlite3
import requests
import urllib3

# REMOVE SSL WARNING

urllib3.disable_warnings(
    urllib3.exceptions.InsecureRequestWarning
)

app = Flask(__name__)
CORS(app)

# DATABASE CONNECTION

def get_db_connection():

    conn = sqlite3.connect('quotes.db')

    conn.row_factory = sqlite3.Row

    return conn

# CREATE TABLE

def create_table():

    conn = get_db_connection()

    conn.execute('''

        CREATE TABLE IF NOT EXISTS quotes (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            quote TEXT,

            author TEXT

        )

    ''')

    conn.commit()

    conn.close()

create_table()

# HOME PAGE

@app.route('/')
def home():

    # FETCH RANDOM QUOTE

    response = requests.get(

        'https://api.quotable.io/random',

        verify=False

    )

    data = response.json()

    quote = data['content']

    author = data['author']

    # SAVE TO DATABASE

    conn = get_db_connection()

    conn.execute(

        '''

        INSERT INTO quotes
        (quote, author)

        VALUES (?, ?)

        ''',

        (quote, author)

    )

    conn.commit()

    # GET HISTORY

    history = conn.execute(

        '''

        SELECT * FROM quotes

        ORDER BY id DESC

        LIMIT 10

        '''

    ).fetchall()

    conn.close()

    return render_template(

        'index.html',

        quote=quote,

        author=author,

        history=history

    )

# NEW QUOTE BUTTON

@app.route('/new_quote')
def new_quote():

    return redirect('/')

# RUN APP

if __name__ == '__main__':

    app.run(debug=True)
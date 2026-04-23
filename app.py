from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

# Create database
def init_db():
    conn = sqlite3.connect('database.db')
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL,
            category TEXT,
            date TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def index():
    category_filter = request.args.get('category')

    conn = sqlite3.connect('database.db')
    cur = conn.cursor()

    if category_filter:
        cur.execute("SELECT * FROM expenses WHERE category=?", (category_filter,))
    else:
        cur.execute("SELECT * FROM expenses")

    data = cur.fetchall()

    cur.execute("SELECT SUM(amount) FROM expenses")
    total = cur.fetchone()[0]

    # Chart data
    cur.execute("SELECT category, SUM(amount) FROM expenses GROUP BY category")
    chart_data = cur.fetchall()

    conn.close()

    labels = [row[0] for row in chart_data]
    values = [row[1] for row in chart_data]

    return render_template('index.html',
                           expenses=data,
                           total=total,
                           labels=labels,
                           values=values)

@app.route('/add', methods=['POST'])
def add():
    amount = request.form['amount']
    category = request.form['category']
    date = request.form['date']

    conn = sqlite3.connect('database.db')
    cur = conn.cursor()
    cur.execute("INSERT INTO expenses (amount, category, date) VALUES (?, ?, ?)",
                (amount, category, date))
    conn.commit()
    conn.close()

    return redirect('/')

@app.route('/delete/<int:id>')
def delete(id):
    conn = sqlite3.connect('database.db')
    cur = conn.cursor()
    cur.execute("DELETE FROM expenses WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)
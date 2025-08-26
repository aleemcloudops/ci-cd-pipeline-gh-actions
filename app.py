from flask import Flask, jsonify
import sqlite3
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

DB_FILE = 'database.db'

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS restaurants (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS food_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        restaurant_id INTEGER,
        name TEXT NOT NULL,
        price REAL,
        is_available INTEGER DEFAULT 1,
        FOREIGN KEY (restaurant_id) REFERENCES restaurants(id)
    )
    ''')

    cursor.execute('SELECT COUNT(*) FROM restaurants')
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO restaurants (name) VALUES ('Pizza Place')")
        cursor.execute("INSERT INTO restaurants (name) VALUES ('Burger Joint')")

    cursor.execute('SELECT COUNT(*) FROM food_items')
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO food_items (restaurant_id, name, price, is_available) VALUES (1, 'Margherita Pizza', 7.5, 1)")
        cursor.execute("INSERT INTO food_items (restaurant_id, name, price, is_available) VALUES (1, 'Pepperoni Pizza', 8.5, 1)")
        cursor.execute("INSERT INTO food_items (restaurant_id, name, price, is_available) VALUES (2, 'Cheeseburger', 5.0, 1)")

    conn.commit()
    conn.close()

@app.route('/api/restaurants', methods=['GET'])
def get_restaurants():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM restaurants")
    rows = cursor.fetchall()
    conn.close()

    restaurants = [{'id': row[0], 'name': row[1]} for row in rows]
    return jsonify(restaurants)

@app.route('/api/restaurants/<int:restaurant_id>/menu', methods=['GET'])
def get_restaurant_menu(restaurant_id):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, name, price FROM food_items WHERE restaurant_id = ? AND is_available = 1",
        (restaurant_id,)
    )
    rows = cursor.fetchall()
    conn.close()

    menu = [{'id': row[0], 'name': row[1], 'price': row[2]} for row in rows]
    return jsonify(menu)

if __name__ == '__main__':
    init_db()
    app.run(debug=True)

from flask import Flask, jsonify, request
import sqlite3
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

DB_FILE = 'database.db'

# ----------------- Database Initialization -----------------
def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    # Restaurants table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS restaurants (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL
    )
    ''')

    # Food items table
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

    # Sample data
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

# ----------------- Home Route -----------------
@app.route('/')
def home():
    return "Welcome to EasyFood API!", 200

# ----------------- GET Routes -----------------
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

# ----------------- POST Routes -----------------
@app.route('/api/restaurants', methods=['POST'])
def add_restaurant():
    data = request.get_json()
    name = data.get('name')
    if not name:
        return jsonify({'error': 'Restaurant name is required'}), 400
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO restaurants (name) VALUES (?)", (name,))
    conn.commit()
    restaurant_id = cursor.lastrowid
    conn.close()
    return jsonify({'id': restaurant_id, 'name': name}), 201

@app.route('/api/restaurants/<int:restaurant_id>/menu', methods=['POST'])
def add_food_item(restaurant_id):
    data = request.get_json()
    name = data.get('name')
    price = data.get('price')
    is_available = data.get('is_available', 1)
    if not name or price is None:
        return jsonify({'error': 'Name and price are required'}), 400

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM restaurants WHERE id = ?", (restaurant_id,))
    if not cursor.fetchone():
        conn.close()
        return jsonify({'error': 'Restaurant not found'}), 404

    cursor.execute(
        "INSERT INTO food_items (restaurant_id, name, price, is_available) VALUES (?, ?, ?, ?)",
        (restaurant_id, name, price, is_available)
    )
    conn.commit()
    item_id = cursor.lastrowid
    conn.close()
    return jsonify({'id': item_id, 'name': name, 'price': price, 'is_available': is_available}), 201

# ----------------- PUT Routes -----------------
@app.route('/api/restaurants/<int:restaurant_id>', methods=['PUT'])
def update_restaurant(restaurant_id):
    data = request.get_json()
    name = data.get('name')
    if not name:
        return jsonify({'error': 'Name is required'}), 400
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("UPDATE restaurants SET name = ? WHERE id = ?", (name, restaurant_id))
    if cursor.rowcount == 0:
        conn.close()
        return jsonify({'error': 'Restaurant not found'}), 404
    conn.commit()
    conn.close()
    return jsonify({'id': restaurant_id, 'name': name})

@app.route('/api/menu/<int:item_id>', methods=['PUT'])
def update_food_item(item_id):
    data = request.get_json()
    name = data.get('name')
    price = data.get('price')
    is_available = data.get('is_available')
    if not name or price is None or is_available is None:
        return jsonify({'error': 'Name, price, and availability are required'}), 400
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE food_items SET name = ?, price = ?, is_available = ? WHERE id = ?",
        (name, price, is_available, item_id)
    )
    if cursor.rowcount == 0:
        conn.close()
        return jsonify({'error': 'Food item not found'}), 404
    conn.commit()
    conn.close()
    return jsonify({'id': item_id, 'name': name, 'price': price, 'is_available': is_available})

# ----------------- DELETE Routes -----------------
@app.route('/api/restaurants/<int:restaurant_id>', methods=['DELETE'])
def delete_restaurant(restaurant_id):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM restaurants WHERE id = ?", (restaurant_id,))
    if cursor.rowcount == 0:
        conn.close()
        return jsonify({'error': 'Restaurant not found'}), 404
    conn.commit()
    conn.close()
    return jsonify({'message': 'Restaurant deleted'})

@app.route('/api/menu/<int:item_id>', methods=['DELETE'])
def delete_food_item(item_id):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM food_items WHERE id = ?", (item_id,))
    if cursor.rowcount == 0:
        conn.close()
        return jsonify({'error': 'Food item not found'}), 404
    conn.commit()
    conn.close()
    return jsonify({'message': 'Food item deleted'})

# ----------------- Global Error Handling -----------------
@app.errorhandler(Exception)
def handle_exception(e):
    return jsonify({'error': str(e)}), 500

# ----------------- Run App -----------------
if __name__ == '__main__':
    init_db()
    app.run(debug=True)

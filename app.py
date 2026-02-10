from flask import Flask, request, jsonify, render_template
import sqlite3

# 1. ALWAYS initialize the app first
app = Flask(__name__)

# 2. Database connection helper
def get_db_connection():
    conn = sqlite3.connect('logs.db')
    conn.row_factory = sqlite3.Row  # Returns rows as dictionaries instead of tuples
    return conn

# 3. Routes (The order of these doesn't matter as much, as long as they are after 'app')
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/logs', methods=['POST'])
def add_log():
    data = request.get_json()
    service_name = data.get('service_name')
    message = data.get('message')
    level = data.get('level')

    if not all([service_name, message, level]):
        return jsonify({"error": "Missing required fields"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO logs (service_name, message, level) VALUES (?, ?, ?)',
        (service_name, message, level)
    )
    conn.commit()
    conn.close()
    return jsonify({"status": "Log recorded successfully"}), 201

@app.route('/api/logs', methods=['GET'])
def get_logs():
    level_filter = request.args.get('level')
    conn = get_db_connection()
    cursor = conn.cursor()

    if level_filter:
        cursor.execute('SELECT * FROM logs WHERE level = ?', (level_filter.capitalize(),))
    else:
        cursor.execute('SELECT * FROM logs')

    logs = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(logs)

# 4. Start the server
if __name__ == '__main__':
    app.run(debug=True)
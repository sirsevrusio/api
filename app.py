from flask import Flask, request, jsonify
import os
import json
from datetime import datetime
from flask_cors import CORS 
import pytz

app = Flask(__name__)
CORS(app)
VERSION = "1.1-smarter"
data_folder = 'data'
data_file = os.path.join(data_folder, 'queries.json')


# Ensure data directory exists
if not os.path.exists(data_folder):
    os.makedirs(data_folder)


# Load existing queries from file or start empty dict
def load_queries():
    if os.path.exists(data_file):
        with open(data_file, 'r') as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return {}
    return {}


# Save queries to file
def save_queries(queries):
    with open(data_file, 'w') as f:
        json.dump(queries, f, indent=4)


@app.route("/")
def index():
    return jsonify({
        "status_ok": True,
        "reason": "",
        "version": VERSION
    })


@app.route('/submit', methods=['GET'])
def handle_query():
    try:
        # Extract parameters
        query_type = request.args.get('type')
        if query_type != 'query':
            return jsonify({'error': 'Invalid type parameter'}), 400

        name = request.args.get('name')
        email = request.args.get('email')
        subject = request.args.get('subject')
        description = request.args.get('description')

        # Basic validation
        if not all([name, email, subject, description]):
            return jsonify({'error': 'Missing required fields'}), 400

        # Get current timestamp in IST
        ist = pytz.timezone('Asia/Kolkata')
        timestamp = datetime.now(ist).strftime('%Y-%m-%d %H:%M:%S %Z')

        new_query = {
            'timestamp': timestamp,
            'name': name,
            'subject': subject,
            'description': description
        }

        queries = load_queries()

        # Append query to the list for the email or create new list
        if email in queries:
            queries[email].append(new_query)
        else:
            queries[email] = [new_query]

        save_queries(queries)

        return jsonify({
            "status": "OK",
            "message": "Query submitted successfully"
        }), 200

    except Exception as e:
        return jsonify({'error': 'An error occurred', 'details': str(e)}), 500


if __name__ == '__main__':
    app.run(port=5050, debug=False)

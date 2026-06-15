from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import os
import re

app = Flask(__name__)
CORS(app)

DB_DIR = "/databases"
os.makedirs(DB_DIR, exist_ok=True)


def get_db_path(db_name):
    safe = re.sub(r"[^\w\-]", "_", db_name)
    return os.path.join(DB_DIR, f"{safe}.db")


def get_connection(db_name):
    return sqlite3.connect(get_db_path(db_name))


@app.route("/api/databases", methods=["GET"])
def list_databases():
    dbs = [f[:-3] for f in os.listdir(DB_DIR) if f.endswith(".db")]
    return jsonify({"databases": sorted(dbs)})


@app.route("/api/databases", methods=["POST"])
def create_database():
    data = request.get_json()
    name = (data or {}).get("name", "").strip()
    if not name:
        return jsonify({"error": "Database name is required"}), 400
    if not re.match(r"^[\w\-]+$", name):
        return jsonify({"error": "Name must be alphanumeric with dashes/underscores"}), 400
    path = get_db_path(name)
    if os.path.exists(path):
        return jsonify({"error": "Database already exists"}), 409
    conn = sqlite3.connect(path)
    conn.close()
    return jsonify({"message": f"Database '{name}' created", "name": name}), 201


@app.route("/api/databases/<db_name>/tables", methods=["GET"])
def list_tables(db_name):
    path = get_db_path(db_name)
    if not os.path.exists(path):
        return jsonify({"error": "Database not found"}), 404
    conn = get_connection(db_name)
    cur = conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
    tables = [row[0] for row in cur.fetchall()]
    conn.close()
    return jsonify({"tables": tables})


@app.route("/api/databases/<db_name>/tables/<table_name>", methods=["GET"])
def get_table_data(db_name, table_name):
    path = get_db_path(db_name)
    if not os.path.exists(path):
        return jsonify({"error": "Database not found"}), 404
    conn = get_connection(db_name)
    try:
        cur = conn.execute(f"PRAGMA table_info({table_name})")
        columns = [row[1] for row in cur.fetchall()]
        cur = conn.execute(f"SELECT * FROM {table_name} LIMIT 500")
        rows = [list(r) for r in cur.fetchall()]
        conn.close()
        return jsonify({"columns": columns, "rows": rows})
    except Exception as e:
        conn.close()
        return jsonify({"error": str(e)}), 400


@app.route("/api/databases/<db_name>/query", methods=["POST"])
def execute_query(db_name):
    path = get_db_path(db_name)
    if not os.path.exists(path):
        return jsonify({"error": "Database not found"}), 404
    data = request.get_json()
    sql = (data or {}).get("sql", "").strip()
    if not sql:
        return jsonify({"error": "SQL query is required"}), 400
    conn = get_connection(db_name)
    try:
        cur = conn.execute(sql)
        if cur.description:
            columns = [d[0] for d in cur.description]
            rows = [list(r) for r in cur.fetchall()]
            conn.commit()
            conn.close()
            return jsonify({"type": "select", "columns": columns, "rows": rows, "rowCount": len(rows)})
        else:
            conn.commit()
            affected = cur.rowcount
            conn.close()
            return jsonify({"type": "exec", "message": f"Query OK — {affected} row(s) affected", "rowCount": affected})
    except Exception as e:
        conn.rollback()
        conn.close()
        return jsonify({"error": str(e)}), 400


@app.route("/api/databases/<db_name>", methods=["DELETE"])
def delete_database(db_name):
    path = get_db_path(db_name)
    if not os.path.exists(path):
        return jsonify({"error": "Database not found"}), 404
    os.remove(path)
    return jsonify({"message": f"Database '{db_name}' deleted"})


if __name__ == "__main__":
    #api runner
    app.run(host="0.0.0.0", port=5000, debug=True)
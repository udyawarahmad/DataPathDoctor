"""Broken: filter value case mismatch."""
from flask import Flask, jsonify
import sqlite3

app = Flask(__name__)

@app.get("/api/stocks")
def list_stocks():
    conn = sqlite3.connect("stocks.db")
    cur = conn.cursor()
    # BUG: rows store status='active' (lowercase); this filter matches nothing.
    cur.execute("SELECT symbol, price FROM stocks WHERE status = 'ACTIVE'")
    rows = [{"symbol": r[0], "price": r[1]} for r in cur.fetchall()]
    conn.close()
    return jsonify(rows)

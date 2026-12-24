import os
from flask import Flask, request, jsonify
import psycopg2
from psycopg2.extras import RealDictCursor

app = Flask(__name__)

VALID_PRIORITIES = {"urgent", "schedule", "cosmetic", "none", "needs_review"}
FILTERS = ("priority", "status", "block")


def get_conn():
    # Settings come from environment variables, so Kubernetes can set them later
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "defects"),
        user=os.getenv("DB_USER", "defect"),
        password=os.getenv("DB_PASSWORD", "devpassword"),
    )


def to_json(row):
    # Turn dates into text so they can be sent as JSON
    for key in ("created_at", "fixed_at"):
        if row.get(key):
            row[key] = row[key].isoformat()
    return row


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/records")
def create_record():
    data = request.get_json(silent=True) or {}

    required = ["block", "street", "defect_type", "confidence", "priority"]
    missing = [f for f in required if f not in data]
    if missing:
        return jsonify(error=f"missing fields: {', '.join(missing)}"), 400
    if data["priority"] not in VALID_PRIORITIES:
        return jsonify(error="invalid priority"), 400

    conn = get_conn()
    try:
        with conn, conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """INSERT INTO reports
                   (block, street, location_note, defect_type, confidence, priority)
                   VALUES (%s, %s, %s, %s, %s, %s)
                   RETURNING *""",
                (data["block"], data["street"], data.get("location_note"),
                 data["defect_type"], data["confidence"], data["priority"]),
            )
            row = cur.fetchone()
    except psycopg2.errors.ForeignKeyViolation:
        return jsonify(error="unknown block/street"), 400
    finally:
        conn.close()

    return jsonify(to_json(row)), 201


@app.get("/records")
def list_records():
    conditions, params = [], []
    for field in FILTERS:
        value = request.args.get(field)
        if value:
            conditions.append(f"{field} = %s")
            params.append(value)

    sql = "SELECT * FROM reports"
    if conditions:
        sql += " WHERE " + " AND ".join(conditions)
    sql += " ORDER BY created_at DESC"

    conn = get_conn()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(sql, params)
            rows = cur.fetchall()
    finally:
        conn.close()

    return jsonify([to_json(r) for r in rows])


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002, debug=True)
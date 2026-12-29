import psycopg
from flask import Flask, jsonify, request
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

MAX_LENGTH = 200
HISTORY = 50

app = Flask(__name__)

# Connection settings come from the PG* environment variables.
pool = ConnectionPool(
    min_size=1,
    max_size=8,
    timeout=5,
    open=True,
    check=ConnectionPool.check_connection,  # recover after a database restart
    kwargs={"row_factory": dict_row, "connect_timeout": 3},
)

with pool.connection(timeout=30) as conn:
    conn.execute(
        """CREATE TABLE IF NOT EXISTS pings (
               id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
               message text NOT NULL,
               created_at timestamptz NOT NULL DEFAULT now()
           )"""
    )


def to_json(row):
    return {**row, "created_at": row["created_at"].isoformat()}


@app.get("/")
def index():
    return app.send_static_file("index.html")


@app.get("/ping")
def ping():
    return "pong\n", 200, {"Content-Type": "text/plain"}


@app.get("/api/pings")
def list_pings():
    with pool.connection() as conn:
        rows = conn.execute(
            "SELECT id, message, created_at FROM pings ORDER BY id DESC LIMIT %s",
            (HISTORY,),
        ).fetchall()
        total = conn.execute("SELECT count(*) AS n FROM pings").fetchone()["n"]
    return jsonify(total=total, pings=[to_json(r) for r in rows])


@app.post("/api/pings")
def add_ping():
    data = request.get_json()
    message = data.get("message") if isinstance(data, dict) else None
    if not isinstance(message, str) or not message.strip():
        return jsonify(error="Enter a message."), 400
    message = message.strip()
    if len(message) > MAX_LENGTH or "\x00" in message:
        return jsonify(error=f"Use at most {MAX_LENGTH} plain text characters."), 400
    with pool.connection() as conn:
        row = conn.execute(
            "INSERT INTO pings (message) VALUES (%s) RETURNING id, message, created_at",
            (message,),
        ).fetchone()
    return jsonify(reply="pong", ping=to_json(row)), 201


@app.errorhandler(psycopg.OperationalError)
def database_down(error):
    app.logger.error("database error: %s", error)
    return jsonify(error="The database is not available."), 503

import os, time

try:
    import mysql.connector
except ImportError:
    mysql = None

_cfg = dict(host=os.getenv("DB_HOST", "localhost"), user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASS", ""), database=os.getenv("DB_NAME", "dam_watch"),
            connection_timeout=5)
_conn = None
_alerts = []
_last_save = 0


def _db():
    """Return a live connection, reconnecting if needed. None if MySQL is unavailable."""
    global _conn
    if mysql is None:
        return None
    try:
        if _conn is None:
            _conn = mysql.connector.connect(**_cfg)
        else:
            _conn.ping(reconnect=True, attempts=2, delay=1)
        return _conn
    except Exception as e:
        print("MySQL unavailable, using in-memory storage:", e)
        _conn = None
        return None


def _load_alerts():
    c = _db()
    if not c:
        return
    try:
        cur = c.cursor(dictionary=True)
        cur.execute("SELECT level, risk, message, ts FROM alerts ORDER BY id DESC LIMIT 8")
        for row in cur.fetchall():
            _alerts.append({"time": row["ts"].strftime("%H:%M:%S"), "level": row["level"],
                            "risk": row["risk"], "message": row["message"]})
        cur.close()
    except Exception as e:
        print("load alerts failed:", e)


_load_alerts()


def save_reading(r, pred):
    global _last_save
    if time.time() - _last_save < 10:   # store one reading every 10 s
        return
    c = _db()
    if not c:
        return
    try:
        cols = list(r) + ["risk", "level"]
        vals = list(r.values()) + [pred["risk"], pred["level"]]
        cur = c.cursor()
        cur.execute(f"INSERT INTO readings ({','.join(cols)}) VALUES ({','.join(['%s']*len(vals))})", vals)
        c.commit()
        cur.close()
        _last_save = time.time()
    except Exception as e:
        print("save_reading failed:", e)


def save_alert(a):
    _alerts.insert(0, a)
    del _alerts[50:]
    c = _db()
    if not c:
        return
    try:
        cur = c.cursor()
        cur.execute("INSERT INTO alerts (level, risk, message) VALUES (%s,%s,%s)",
                    (a["level"], a["risk"], a["message"]))
        c.commit()
        cur.close()
    except Exception as e:
        print("save_alert failed:", e)


def recent_alerts(n=8):
    return _alerts[:n]

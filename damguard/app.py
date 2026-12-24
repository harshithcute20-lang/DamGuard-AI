import math, random, threading, time
from flask import Flask, jsonify, render_template, request
import db
from alerts import dispatch, PRECAUTIONS
from model import RiskModel, FEATURES

app = Flask(__name__)
model = RiskModel()
DAM = {"name": "Demo dam", "lat": 10.400, "lon": 77.270}
TARGET = {"normal": [65, 5, 0.8, 0.1, 4, 55], "watch": [82, 22, 4, 0.5, 25, 70],
          "critical": [95, 45, 8, 1.2, 60, 90]}
NOISE = [1, 1.5, 0.3, 0.03, 2, 2]
VILLAGES = [("Riverside A", 10.405, 77.300, 1800), ("Riverside B", 10.412, 77.330, 2400),
            ("Riverside C", 10.420, 77.365, 3100), ("Riverside D", 10.431, 77.400, 5200),
            ("Riverside E", 10.445, 77.440, 4100), ("Riverside F", 10.460, 77.485, 7600)]
state = {"scenario": "normal", "reading": dict(zip(FEATURES, TARGET["normal"])),
         "pred": {"risk": 0, "level": "safe"}, "history": []}
lock = threading.Lock()

def km(lat1, lon1, lat2, lon2):
    p = math.pi / 180
    a = math.sin((lat2-lat1)*p/2)**2 + math.cos(lat1*p)*math.cos(lat2*p)*math.sin((lon2-lon1)*p/2)**2
    return 12742 * math.asin(math.sqrt(a))

def impact(risk):
    # Illustrative demo only, not a real flood forecast.
    scale, out = 0.3 + 0.7*risk, []
    for name, lat, lon, pop in VILLAGES:
        d = km(DAM["lat"], DAM["lon"], lat, lon)
        depth = 14*scale*math.exp(-d/9)
        zone = "extreme" if depth > 3 else "high" if depth > 1 else "moderate" if depth > 0.3 else "low"
        out.append({"name": name, "lat": lat, "lon": lon, "population": pop, "distance_km": round(d, 1),
                    "depth_m": round(depth, 1), "arrival_min": round(d/(18*(0.5+0.5*scale))*60), "zone": zone})
    return out


def tick():
    while True:
        try:
            with lock:
                r = state["reading"]
                for f, t, n in zip(FEATURES, TARGET[state["scenario"]], NOISE):
                    r[f] = round(max(0, r[f] + 0.25*(t-r[f]) + random.gauss(0, n)), 2)

                pred = model.predict(r)
                state["pred"] = pred
                state["history"] = (state["history"] + [pred["risk"]])[-60:]
                snap, imp = dict(r), impact(pred["risk"])

            dispatch(pred["level"], pred["risk"], imp, db.save_alert)
            db.save_reading(snap, pred)

        except Exception as e:
            print("tick error:", e, flush=True)

        print("DAMGUARD MONITOR RUNNING", flush=True)
        time.sleep(2)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/state")
def api_state():
    try:
        alerts = db.recent_alerts()
    except Exception as e:
        print("database error:", e)
        alerts = []
    with lock:
        return jsonify(reading=state["reading"], pred=state["pred"], scenario=state["scenario"],
                       history=state["history"], precautions=PRECAUTIONS[state["pred"]["level"]], alerts=alerts)

@app.route("/api/scenario", methods=["POST"])
def api_scenario():
    s = (request.get_json(silent=True) or {}).get("scenario")
    if s not in TARGET:
        return jsonify(error="unknown scenario"), 400
    with lock:
        state["scenario"] = s
    return jsonify(ok=True)

@app.route("/api/impact")
def api_impact():
    with lock:
        risk = state["pred"]["risk"]
    return jsonify(dam=DAM, impact=impact(risk))


_monitor_started = False

def start_monitor():
    global _monitor_started

    if not _monitor_started:
        _monitor_started = True
        print("DAMGUARD MONITOR STARTING", flush=True)
        threading.Thread(target=tick, daemon=True).start()

# Start monitoring when Gunicorn imports this file
start_monitor()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)

# DamGuard AI

Flask dashboard for dam failure monitoring: live sensors, risk score, flood-impact map and a 3D breach simulation.

## Run
1. `pip install -r requirements.txt`
2. (Optional) MySQL: run `setup.sql`, then set `DB_USER`, `DB_PASS` (and `DB_HOST`, `DB_NAME` if different).
   Without MySQL the app keeps data in memory.
3. (Optional) Email alerts: set `ALERT_SMTP_HOST`, `ALERT_TO`, and if needed
   `ALERT_SMTP_PORT`, `ALERT_USER`, `ALERT_PASS`, `ALERT_FROM`.
4. `python app.py`, then open http://127.0.0.1:5000

The page loads Leaflet, three.js and Google Fonts from CDNs, so it needs an internet connection.
The risk model is trained on synthetic data: treat it as a prototype, not a validated predictor.

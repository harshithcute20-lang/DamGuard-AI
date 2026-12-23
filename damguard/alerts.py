import os, smtplib, threading, time
from email.message import EmailMessage

PRECAUTIONS = {
    "safe": ["No action needed.", "Keep sensors and sirens on routine checks."],
    "watch": ["Stay informed through official channels.", "Move vehicles and valuables away from the riverbank.",
              "Keep an emergency kit and documents ready."],
    "danger": ["Evacuate low-lying areas now and move to higher ground.",
               "Follow the marked evacuation routes; do not cross flooded roads.",
               "Switch off electricity and gas before leaving.", "Help children, elderly and disabled neighbours."],
}
_last = {"level": "safe"}


def _email(subject, body):
    host, to = os.getenv("ALERT_SMTP_HOST"), os.getenv("ALERT_TO")
    if not (host and to):
        return
    m = EmailMessage()
    m["Subject"], m["From"], m["To"] = subject, os.getenv("ALERT_FROM", "alerts@damwatch.local"), to
    m.set_content(body)
    user, pw = os.getenv("ALERT_USER"), os.getenv("ALERT_PASS")
    with smtplib.SMTP(host, int(os.getenv("ALERT_SMTP_PORT", 587)), timeout=10) as s:
        s.starttls()
        if user:
            s.login(user, pw or "")
        s.send_message(m)


def dispatch(level, risk, impact, save):
    """Fires only when the level changes. Email is sent in a background thread so a slow
    mail server never blocks the dashboard. Add SMS (e.g. Twilio) next to _email."""
    if level == _last["level"]:
        return None
    _last["level"] = level
    n = sum(v["population"] for v in impact if v["zone"] != "low")
    a = {"time": time.strftime("%H:%M:%S"), "level": level, "risk": risk,
         "message": f"Risk is {level} ({risk:.0%}). About {n} people live in moderate-or-worse flood zones.",
         "precautions": PRECAUTIONS[level]}
    save(a)

    def _send():
        try:
            _email(f"Dam alert: {level}", a["message"] + "\n- " + "\n- ".join(a["precautions"]))
        except Exception as e:
            print("email failed:", e)

    threading.Thread(target=_send, daemon=True).start()
    return a

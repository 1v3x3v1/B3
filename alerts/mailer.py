import os
import queue
import smtplib
import threading
import time
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

GMAIL_SENDER = os.environ.get("GMAIL_SENDER", "")
GMAIL_APP_PASS = os.environ.get("GMAIL_APP_PASS", "")
GMAIL_RECIPIENT = os.environ.get("GMAIL_RECIPIENT", GMAIL_SENDER)

EMAIL_COOLDOWN_SECS = 60
_cooldown = {}
_queue = queue.Queue()


def _build_html(subject, body):
    color = "#C00000" if any(k in subject for k in ("FAILED", "ESCALATE", "TAMPER")) else "#C55A11"
    rows = "".join(
        f"<tr><td style='padding:6px 12px;font-family:monospace;font-size:13px;"
        f"border-bottom:1px solid #eee;white-space:pre'>{line}</td></tr>"
        for line in body.strip().split("\n")
    )
    return (
        "<html><body style='margin:0;padding:0;background:#f4f4f4'>"
        "<table width='600' cellpadding='0' cellspacing='0' style='margin:32px auto;"
        "background:#fff;border-radius:8px;border:1px solid #ddd;overflow:hidden'>"
        f"<tr><td style='background:{color};padding:16px 24px;color:#fff;"
        f"font-family:sans-serif;font-size:18px;font-weight:bold'>{subject}</td></tr>"
        f"<tr><td style='padding:4px 0'><table width='100%'>{rows}</table></td></tr>"
        f"<tr><td style='padding:12px 24px;font-family:sans-serif;font-size:11px;"
        f"color:#999;border-top:1px solid #eee'>B3 On-Call Agent · "
        f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</td></tr>"
        "</table></body></html>"
    )


def _worker():
    while True:
        item = _queue.get()
        if item is None:
            break
        subject, body = item
        try:
            if not (GMAIL_SENDER and GMAIL_APP_PASS and GMAIL_RECIPIENT):
                continue
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = GMAIL_SENDER
            msg["To"] = GMAIL_RECIPIENT
            msg.attach(MIMEText(body, "plain"))
            msg.attach(MIMEText(_build_html(subject, body), "html"))
            with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=15) as server:
                server.login(GMAIL_SENDER, GMAIL_APP_PASS)
                server.sendmail(GMAIL_SENDER, GMAIL_RECIPIENT, msg.as_string())
            print(f"[alert] Email sent -> {GMAIL_RECIPIENT}")
        except Exception as e:
            print(f"[alert] Email failed: {e}")
        finally:
            _queue.task_done()


threading.Thread(target=_worker, daemon=True).start()


def send_alert(title, service, details, level="WARNING"):
    if not (GMAIL_SENDER and GMAIL_APP_PASS and GMAIL_RECIPIENT):
        return
    key = f"{title}|{service}"
    if time.time() - _cooldown.get(key, 0) < EMAIL_COOLDOWN_SECS:
        return
    _cooldown[key] = time.time()
    tag = "XX" if level == "ERROR" else "!!"
    lines = [
        f"[{tag}] {title}",
        f"Time    : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"Service : {service}",
        "",
    ]
    for label, value in details:
        lines.append(f"  {str(label):<20} {value}")
    _queue.put((f"[B3 ALERT] {title} - {service}", "\n".join(lines)))

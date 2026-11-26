
import json
import os
import time
import logging
import smtplib
import requests

from pathlib import Path
from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()

API_BASE_URL = os.getenv(
    "API_BASE_URL",
    "http://127.0.0.1:8000"
)

SMTP_HOST = os.getenv("SMTP_HOST")
SMTP_PORT = int(os.getenv("SMTP_PORT", "465"))
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
ALERT_FROM = os.getenv("ALERT_FROM")
ALERT_TO = os.getenv("ALERT_TO")

CHECK_INTERVAL = 60

STATE_FILE = Path(__file__).with_name(
    "sent_alerts.json"
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)


def load_sent_alerts():
    if not STATE_FILE.exists():
        return set()

    try:
        with open(STATE_FILE, "r", encoding="utf-8") as file:
            return set(json.load(file))

    except (json.JSONDecodeError, OSError):
        logging.exception("Could not read alert state file.")
        return set()


def save_sent_alerts(sent_alerts):
    with open(STATE_FILE, "w", encoding="utf-8") as file:
        json.dump(sorted(sent_alerts), file, indent=4)


def extract_records(data):
    if isinstance(data, list):
        return data

    if isinstance(data, dict):
        for key in (
            "incidents",
            "breaches",
            "records",
            "results"
        ):
            if isinstance(data.get(key), list):
                return data[key]

    return []


def send_email(subject, body):
    required_settings = [
        SMTP_HOST,
        SMTP_USER,
        SMTP_PASSWORD,
        ALERT_FROM,
        ALERT_TO
    ]

    if not all(required_settings):
        logging.error(
            "Email settings are incomplete. Check the .env file."
        )
        return False

    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = ALERT_FROM
    message["To"] = ALERT_TO
    message.set_content(body)

    try:
        if SMTP_PORT == 465:
            with smtplib.SMTP_SSL(
                SMTP_HOST,
                SMTP_PORT,
                timeout=15
            ) as server:
                server.login(SMTP_USER, SMTP_PASSWORD)
                server.send_message(message)
        else:
            with smtplib.SMTP(
                SMTP_HOST,
                SMTP_PORT,
                timeout=15
            ) as server:
                server.ehlo()
                server.starttls()
                server.ehlo()
                server.login(SMTP_USER, SMTP_PASSWORD)
                server.send_message(message)

        logging.info("Email sent: %s", subject)
        return True

    except (smtplib.SMTPException, OSError):
        logging.exception("Email delivery failed.")
        return False


def fetch_api_data(endpoint):
    try:
        response = requests.get(
            f"{API_BASE_URL}{endpoint}",
            timeout=15
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException:
        logging.exception("Could not fetch %s", endpoint)
        return None


def check_critical_incidents(sent_alerts):
    data = fetch_api_data(
        "/incidents?severity=P1&status=OPEN"
    )

    if data is None:
        return

    incidents = extract_records(data)

    for incident in incidents:
        incident_id = incident.get("incident_id")

        if incident_id is None:
            logging.warning(
                "Skipping incident without incident_id."
            )
            continue

        alert_key = f"P1_INCIDENT:{incident_id}"

        if alert_key in sent_alerts:
            continue

        subject = (
            f"CRITICAL INCIDENT ALERT - "
            f"{incident.get('incident_number', incident_id)}"
        )

        body = f"""
A new P1 critical incident was detected.

Incident ID: {incident_id}
Incident Number: {incident.get('incident_number', 'N/A')}
Title: {incident.get('title', 'N/A')}
Severity: {incident.get('severity', 'P1')}
Status: {incident.get('status', 'N/A')}
Created At: {incident.get('created_at', 'N/A')}

Please investigate this incident.
"""

        if send_email(subject, body):
            sent_alerts.add(alert_key)
            save_sent_alerts(sent_alerts)


def check_sla_breaches(sent_alerts):
    data = fetch_api_data("/sla/breaches")

    if data is None:
        return

    breaches = extract_records(data)

    for breach in breaches:

        incident_id = breach.get("incident_id")

        if incident_id is None:
            logging.warning(
                "Skipping SLA breach without incident_id."
            )
            continue

        breach_type = (
            breach.get("breach_type")
            or breach.get("breach_category")
            or "SLA_BREACH"
        )

        alert_key = (
            f"SLA_BREACH:{incident_id}:{breach_type}"
        )

        if alert_key in sent_alerts:
            continue

        subject = (
            f"SLA BREACH ALERT - Incident {incident_id}"
        )

        body = f"""
An SLA breach was detected.

Incident ID: {incident_id}
Incident Number: {breach.get('incident_number', 'N/A')}
Breach Type: {breach_type}
Severity: {breach.get('severity', 'N/A')}
Response Breached: {breach.get('response_breached', 'N/A')}
Resolution Breached: {breach.get('resolution_breached', 'N/A')}
Escalation Level: {breach.get('escalation_level', 'N/A')}

Please review the incident and take appropriate action.
"""

        if send_email(subject, body):
            sent_alerts.add(alert_key)
            save_sent_alerts(sent_alerts)


def run_alert_worker():
    logging.info("Email alert worker started.")

    sent_alerts = load_sent_alerts()

    while True:
        try:
            check_critical_incidents(sent_alerts)
            check_sla_breaches(sent_alerts)

        except Exception:
            logging.exception("Alert worker cycle failed.")

        logging.info(
            "Next alert check in %s seconds.",
            CHECK_INTERVAL
        )

        time.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    try:
        run_alert_worker()

    except KeyboardInterrupt:
        logging.info("Email alert worker stopped.")

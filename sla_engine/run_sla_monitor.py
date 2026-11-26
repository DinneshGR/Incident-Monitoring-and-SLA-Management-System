
import time
import logging

from sla_engine.config import MONITOR_INTERVAL_SECONDS
from sla_engine.sla_monitor import check_sla_breaches
from sla_engine.escalation import process_escalations


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)


def run_monitor():

    logging.info("SLA Monitoring Engine started.")

    while True:

        try:
            results = check_sla_breaches()

            escalations = process_escalations()

            logging.info(
                "Incidents checked: %s | "
                "Response breaches: %s | "
                "Resolution breaches: %s | "
                "Escalations: %s",
                results["checked"],
                results["response_breaches"],
                results["resolution_breaches"],
                escalations
            )

        except Exception:

            logging.exception(
                "SLA monitoring cycle failed."
            )

        logging.info(
            "Next check in %s seconds.",
            MONITOR_INTERVAL_SECONDS
        )

        time.sleep(MONITOR_INTERVAL_SECONDS)


if __name__ == "__main__":

    try:
        run_monitor()

    except KeyboardInterrupt:
        logging.info("SLA Monitoring Engine stopped.")

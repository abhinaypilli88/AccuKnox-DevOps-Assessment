import argparse
import logging
import time
from pathlib import Path

import requests


LOG_FILE = Path(__file__).resolve().parent / "application_health.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


def check_application(url, timeout, ca_cert=None):
    start_time = time.perf_counter()

    try:
        response = requests.get(
            url,
            timeout=timeout,
            verify=ca_cert if ca_cert else True,
            allow_redirects=False
        )

        response_time = (
            time.perf_counter() - start_time
        ) * 1000

        if 200 <= response.status_code < 300:
            logger.info(
                "Application UP | URL: %s | "
                "Status: %d | Response time: %.2f ms",
                url,
                response.status_code,
                response_time
            )

            return True

        logger.error(
            "Application DOWN | URL: %s | "
            "Status: %d | Response time: %.2f ms",
            url,
            response.status_code,
            response_time
        )

    except requests.exceptions.SSLError as error:
        logger.error(
            "Application DOWN | TLS certificate error | %s",
            error
        )

    except requests.exceptions.Timeout:
        logger.error(
            "Application DOWN | Request timed out | URL: %s",
            url
        )

    except requests.exceptions.ConnectionError:
        logger.error(
            "Application DOWN | Connection failed | URL: %s",
            url
        )

    except requests.exceptions.RequestException as error:
        logger.error(
            "Application DOWN | Request failed | %s",
            error
        )

    return False


def positive_number(value):
    number = int(value)

    if number < 1:
        raise argparse.ArgumentTypeError(
            "Value must be at least 1."
        )

    return number


def main():
    parser = argparse.ArgumentParser(
        description="Application Health Checker"
    )

    parser.add_argument(
        "--url",
        required=True,
        help="Application URL to monitor"
    )

    parser.add_argument(
        "--timeout",
        type=positive_number,
        default=5
    )

    parser.add_argument(
        "--interval",
        type=positive_number,
        default=10
    )

    parser.add_argument(
        "--ca-cert",
        help="Path to trusted TLS certificate"
    )

    parser.add_argument(
        "--once",
        action="store_true",
        help="Perform a single health check"
    )

    args = parser.parse_args()

    if args.ca_cert and not Path(args.ca_cert).is_file():
        parser.error("TLS certificate file not found.")

    logger.info("Application Health Checker started.")
    logger.info("Monitoring URL: %s", args.url)
    logger.info("Log file: %s", LOG_FILE)

    try:
        while True:
            healthy = check_application(
                args.url,
                args.timeout,
                args.ca_cert
            )

            if args.once:
                return 0 if healthy else 1

            time.sleep(args.interval)

    except KeyboardInterrupt:
        logger.info("Application monitoring stopped by user.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

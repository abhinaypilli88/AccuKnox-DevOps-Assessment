import argparse
import logging
import os
import time
from pathlib import Path

import psutil


LOG_FILE = Path(__file__).resolve().parent / "system_health.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


def check_threshold(resource, usage, threshold):
    if usage > threshold:
        logger.warning(
            "%s usage is %.2f%% - exceeds %.2f%% threshold!",
            resource, usage, threshold
        )
    else:
        logger.info(
            "%s usage: %.2f%% - NORMAL",
            resource, usage
        )


def monitor_processes():
    processes = []

    for process in psutil.process_iter(
        ["pid", "name", "memory_percent"]
    ):
        try:
            processes.append(process.info)

        except (
            psutil.NoSuchProcess,
            psutil.AccessDenied,
            psutil.ZombieProcess
        ):
            continue

    logger.info(
        "Total processes: %d",
        len(psutil.pids())
    )

    top_processes = sorted(
        processes,
        key=lambda p: p["memory_percent"] or 0,
        reverse=True
    )[:5]

    logger.info("Top 5 processes by memory usage:")

    for process in top_processes:
        logger.info(
            "PID: %s | Name: %s | Memory: %.2f%%",
            process["pid"],
            process["name"],
            process["memory_percent"] or 0
        )


def monitor_system(args):
    logger.info("=" * 55)
    logger.info("SYSTEM HEALTH REPORT")
    logger.info("=" * 55)

    cpu_usage = psutil.cpu_percent(interval=1)

    memory = psutil.virtual_memory()

    disk_path = Path.home().anchor or os.sep
    disk = psutil.disk_usage(disk_path)

    check_threshold(
        "CPU", cpu_usage, args.cpu_threshold
    )

    check_threshold(
        "Memory", memory.percent, args.memory_threshold
    )

    check_threshold(
        "Disk", disk.percent, args.disk_threshold
    )

    logger.info("Disk monitored: %s", disk_path)

    monitor_processes()

    logger.info("=" * 55)


def percentage(value):
    number = float(value)

    if not 0 <= number <= 100:
        raise argparse.ArgumentTypeError(
            "Threshold must be between 0 and 100."
        )

    return number


def positive_interval(value):
    number = int(value)

    if number < 1:
        raise argparse.ArgumentTypeError(
            "Interval must be at least 1 second."
        )

    return number


def main():
    parser = argparse.ArgumentParser(
        description="System Health Monitoring Script"
    )

    parser.add_argument(
        "--cpu-threshold",
        type=percentage,
        default=80
    )

    parser.add_argument(
        "--memory-threshold",
        type=percentage,
        default=80
    )

    parser.add_argument(
        "--disk-threshold",
        type=percentage,
        default=80
    )

    parser.add_argument(
        "--interval",
        type=positive_interval,
        default=10
    )

    parser.add_argument(
        "--once",
        action="store_true",
        help="Run a single health check"
    )

    args = parser.parse_args()

    logger.info("System Health Monitor started.")
    logger.info("Log file: %s", LOG_FILE)

    try:
        while True:
            monitor_system(args)

            if args.once:
                break

            time.sleep(args.interval)

    except KeyboardInterrupt:
        logger.info("Monitoring stopped by user.")

    except Exception:
        logger.exception("System monitoring failed.")
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

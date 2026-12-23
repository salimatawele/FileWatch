
import argparse
import hashlib
import json
import time
import logging
import os
import fnmatch
from pathlib import Path

# ==================================================
# CONFIGURATION
# ==================================================

ALGORITHM = "sha256"
CHECK_INTERVAL = 5

BASE_DIR = Path(__file__).resolve().parent
TEST_FOLDER = BASE_DIR / "test_folder"
BASELINE_FILE = BASE_DIR / "baseline.json"
LOG_FILE = BASE_DIR / "filewatch.log"
CONFIG_FILE = BASE_DIR / "config.json"

DEFAULT_IGNORE_PATTERNS = [
    "*.tmp",
    "*.log",
    ".git",
    "__pycache__"
]

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8"
)


# ==================================================
# LOAD IGNORE CONFIGURATION
# ==================================================

def load_ignore_patterns():
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as file:
            config = json.load(file)

        patterns = config.get("ignore", [])

        if not isinstance(patterns, list) or not all(
            isinstance(pattern, str) for pattern in patterns
        ):
            raise ValueError("'ignore' must be a list of strings")

        return patterns

    except (OSError, json.JSONDecodeError, ValueError) as error:
        logging.error("Configuration error: %s", error)
        print(f"Configuration error: {error}")
        print("Using default ignore rules.")
        return DEFAULT_IGNORE_PATTERNS.copy()


# ==================================================
# CHECK IF A FILE OR DIRECTORY MUST BE IGNORED
# ==================================================

def is_ignored(path, patterns):
    path = Path(path)

    for pattern in patterns:
        pattern = pattern.strip().lower()

        if not pattern:
            continue

        # Check filename
        if fnmatch.fnmatchcase(path.name.lower(), pattern):
            return True

        # Check complete relative path
        if fnmatch.fnmatchcase(path.as_posix().lower(), pattern):
            return True

        # Check every directory or filename component
        for part in path.parts:
            if fnmatch.fnmatchcase(part.lower(), pattern):
                return True

    return False


# ==================================================
# HASH FILE
# ==================================================

def hash_file(path, algorithm=ALGORITHM):
    if algorithm not in ("sha256", "sha1"):
        raise ValueError("Unsupported hashing algorithm")

    hash_object = hashlib.new(algorithm)

    try:
        with open(path, "rb") as file:
            while True:
                chunk = file.read(4096)

                if not chunk:
                    break

                hash_object.update(chunk)

        return hash_object.hexdigest()

    except OSError as error:
        logging.error("Error reading %s: %s", path, error)
        print(f"Unable to read {path}: {error}")
        return None


# ==================================================
# BUILD FILE SNAPSHOT
# ==================================================

def build_snapshot(folder):
    snapshot = {}

    folder = Path(folder).resolve()
    ignore_patterns = load_ignore_patterns()

    print("Ignore rules loaded:", ignore_patterns)

    if not folder.is_dir():
        print(f"Folder not found: {folder}")
        logging.error("Folder not found: %s", folder)
        return snapshot

    def handle_walk_error(error):
        logging.error("Directory scanning error: %s", error)
        print(f"Directory scanning error: {error}")

    for root, directories, files in os.walk(
        folder,
        topdown=True,
        onerror=handle_walk_error
    ):

        root_path = Path(root)

        # Exclude ignored directories
        directories[:] = [
            directory
            for directory in directories
            if not is_ignored(
                (root_path / directory).relative_to(folder),
                ignore_patterns
            )
        ]

        # Scan files
        for filename in files:
            file_path = root_path / filename
            relative_path = file_path.relative_to(folder)

            # Exclude ignored files
            if is_ignored(relative_path, ignore_patterns):
                print(f"IGNORED: {relative_path}")
                continue

            file_hash = hash_file(file_path, ALGORITHM)

            if file_hash is not None:
                snapshot[relative_path.as_posix()] = file_hash

    return snapshot


# ==================================================
# SAVE BASELINE
# ==================================================

def save_baseline(snapshot, baseline_file=None):
    if baseline_file is None:
        baseline_file = BASELINE_FILE

    try:
        with open(baseline_file, "w", encoding="utf-8") as file:
            json.dump(snapshot, file, indent=4)

        print("\nBaseline saved successfully!")
        logging.info("Baseline saved successfully")

    except OSError as error:
        print(f"Error saving baseline: {error}")
        logging.error("Error saving baseline: %s", error)


# ==================================================
# LOAD BASELINE
# ==================================================

def load_baseline(baseline_file=None):
    if baseline_file is None:
        baseline_file = BASELINE_FILE

    try:
        with open(baseline_file, "r", encoding="utf-8") as file:
            baseline = json.load(file)

        if not isinstance(baseline, dict):
            raise ValueError("Invalid baseline format")

        return baseline

    except (OSError, json.JSONDecodeError, ValueError) as error:
        logging.error("Error loading baseline: %s", error)
        print(f"Error loading baseline: {error}")
        return None


# ==================================================
# FILTER OLD BASELINE USING IGNORE RULES
# ==================================================

def filter_snapshot(snapshot, patterns):
    return {
        path: file_hash
        for path, file_hash in snapshot.items()
        if not is_ignored(Path(path), patterns)
    }


# ==================================================
# COMPARE SNAPSHOTS
# ==================================================

def compare_snapshots(previous, current):
    previous_files = set(previous.keys())
    current_files = set(current.keys())

    added = current_files - previous_files
    deleted = previous_files - current_files

    modified = {
        path
        for path in previous_files & current_files
        if previous[path] != current[path]
    }

    return {
        "added": added,
        "modified": modified,
        "deleted": deleted
    }


# ==================================================
# DISPLAY DETECTED CHANGES
# ==================================================

def display_changes(changes):
    added = changes["added"]
    modified = changes["modified"]
    deleted = changes["deleted"]

    print("\nFILEWATCH - CHANGE DETECTION")
    print("-" * 50)

    for path in sorted(added):
        print(f"\033[92m + ADDED: {path}\033[0m")
        logging.warning("File added: %s", path)

    for path in sorted(modified):
        print(f"\033[93m * MODIFIED: {path}\033[0m")
        logging.warning("File modified: %s", path)

    for path in sorted(deleted):
        print(f"\033[91m - DELETED: {path}\033[0m")
        logging.warning("File deleted: %s", path)

    if not added and not modified and not deleted:
        print("No changes detected.")
        logging.info("No changes detected")


# ==================================================
# CHECK CHANGES
# ==================================================

def check_changes(folder=None, baseline_file=None):
    if folder is None:
        folder = TEST_FOLDER

    if baseline_file is None:
        baseline_file = BASELINE_FILE

    baseline = load_baseline(baseline_file)

    if baseline is None:
        print("Please create a valid baseline first.")
        return None

    patterns = load_ignore_patterns()

    # Remove previously recorded ignored files
    baseline = filter_snapshot(baseline, patterns)

    current_snapshot = build_snapshot(folder)

    changes = compare_snapshots(baseline, current_snapshot)

    display_changes(changes)

    return changes


# ==================================================
# CONTINUOUS MONITORING
# ==================================================

def watch_folder(folder=None, baseline_file=None, interval=CHECK_INTERVAL):
    if folder is None:
        folder = TEST_FOLDER

    if baseline_file is None:
        baseline_file = BASELINE_FILE

    previous_snapshot = load_baseline(baseline_file)

    if previous_snapshot is None:
        print("Create a valid baseline before monitoring.")
        return

    patterns = load_ignore_patterns()

    previous_snapshot = filter_snapshot(
        previous_snapshot,
        patterns
    )

    print("\nFILEWATCH - CONTINUOUS MONITORING")
    print("-" * 50)
    print(f"Monitoring folder: {folder}")
    print(f"Check interval: {interval} seconds")
    print("\nPress Ctrl+C to stop monitoring.\n")

    logging.info("Continuous monitoring started")

    try:
        while True:
            current_snapshot = build_snapshot(folder)

            changes = compare_snapshots(
                previous_snapshot,
                current_snapshot
            )

            if any(changes.values()):
                display_changes(changes)
            else:
                print("No changes detected.")

            # Update previous snapshot
            # Prevents repeated alerts
            previous_snapshot = current_snapshot

            time.sleep(interval)

    except KeyboardInterrupt:
        print("\nMonitoring stopped.")
        logging.info("Continuous monitoring stopped")


# ==================================================
# MAIN
# ==================================================

def main():
    parser = argparse.ArgumentParser(
        description="FileWatch - File Integrity Monitor"
    )

    parser.add_argument(
        "command",
        choices=["baseline", "check", "watch"],
        help="Create a baseline, detect changes or monitor continuously"
    )

    args = parser.parse_args()

    logging.info("FileWatch started")

    if args.command == "baseline":

        print("\nFILEWATCH - SHA-256 FILE INTEGRITY MONITOR")
        print("-" * 50)

        snapshot = build_snapshot(TEST_FOLDER)

        for file_path, file_hash in sorted(snapshot.items()):
            print(f"\nFile: {file_path}")
            print(f"SHA-256: {file_hash}")

        print(f"\nTotal files scanned: {len(snapshot)}")

        save_baseline(snapshot)

    elif args.command == "check":
        check_changes()

    elif args.command == "watch":
        watch_folder()


if __name__ == "__main__":
    main()


import argparse
import hashlib
import json
from pathlib import Path

ALGORITHM = "sha256"

TEST_FOLDER = Path(__file__).parent / "test_folder"
BASELINE_FILE = Path(__file__).parent / "baseline.json"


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

    except OSError as e:
        print(f"Erreur avec {path}: {e}")
        return None


def build_snapshot(folder):
    snapshot = {}

    for file_path in folder.rglob("*"):
        if file_path.is_file():
            file_hash = hash_file(file_path, ALGORITHM)

            if file_hash is not None:
                relative_path = file_path.relative_to(folder)
                snapshot[relative_path.as_posix()] = file_hash

    return snapshot


def save_baseline(snapshot, baseline_file=None):
    if baseline_file is None:
        baseline_file = BASELINE_FILE

    with open(baseline_file, "w") as file:
        json.dump(snapshot, file, indent=4)

    print("Baseline saved successfully!")


def load_baseline(baseline_file=None):
    if baseline_file is None:
        baseline_file = BASELINE_FILE

    with open(baseline_file, "r") as file:
        return json.load(file)


def check_changes(folder=None, baseline_file=None):
    if folder is None:
        folder = TEST_FOLDER

    if baseline_file is None:
        baseline_file = BASELINE_FILE

    baseline = load_baseline(baseline_file)
    current_snapshot = build_snapshot(folder)

    baseline_files = set(baseline.keys())
    current_files = set(current_snapshot.keys())

    added = current_files - baseline_files
    deleted = baseline_files - current_files

    modified = {
        path for path in baseline_files & current_files
        if baseline[path] != current_snapshot[path]
    }

    print("\nFILEWATCH - CHANGE DETECTION")
    print("-" * 50)

    print("\nADDED FILES:")
    for path in sorted(added):
        print(f" + {path}")

    print("\nMODIFIED FILES:")
    for path in sorted(modified):
        print(f" * {path}")

    print("\nDELETED FILES:")
    for path in sorted(deleted):
        print(f" - {path}")

    if not added and not modified and not deleted:
        print("\nNo changes detected.")

    return {
        "added": added,
        "modified": modified,
        "deleted": deleted
    }


def main():
    parser = argparse.ArgumentParser(
        description="FileWatch - File Integrity Monitor"
    )

    parser.add_argument(
        "command",
        choices=["baseline", "check"],
        help="Create a baseline or detect file changes"
    )

    args = parser.parse_args()

    if args.command == "baseline":
        print("FILEWATCH - SHA-256 FILE INTEGRITY MONITOR")
        print("-" * 50)

        snapshot = build_snapshot(TEST_FOLDER)

        for file_path, file_hash in snapshot.items():
            print(f"\nFile: {file_path}")
            print(f"SHA-256: {file_hash}")

        print(f"\nTotal files scanned: {len(snapshot)}")

        save_baseline(snapshot)

    elif args.command == "check":
        check_changes()


if __name__ == "__main__":
    main()

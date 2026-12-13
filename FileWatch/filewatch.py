import hashlib
from pathlib import Path

ALGORITHM = "sha1"

def hash_file(path, algorithm="sha256"):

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

TEST_FOLDER = Path(__file__).parent / "test_folder"

print("FILEWATCH - SHA-256 FILE INTEGRITY MONITOR")
print("-" * 50)

for file_path in TEST_FOLDER.iterdir():

    if file_path.is_file():

        file_hash = hash_file(file_path, ALGORITHM)

        if file_hash:
            print(f"\nFile: {file_path.name}")
            print(f"{ALGORITHM.upper()}: {file_hash}")
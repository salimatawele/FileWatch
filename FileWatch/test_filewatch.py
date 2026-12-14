
import hashlib
import json

from filewatch import (
    hash_file,
    build_snapshot,
    save_baseline,
    load_baseline,
    check_changes
)


def test_hash_file(tmp_path):
    file = tmp_path / "test.txt"
    file.write_text("Hello FileWatch")

    expected = hashlib.sha256(b"Hello FileWatch").hexdigest()

    assert hash_file(file) == expected


def test_build_snapshot(tmp_path):
    folder = tmp_path / "test_folder"
    folder.mkdir()

    (folder / "file1.txt").write_text("Hello")
    (folder / "file2.txt").write_text("World")

    snapshot = build_snapshot(folder)

    assert len(snapshot) == 2
    assert "file1.txt" in snapshot
    assert "file2.txt" in snapshot


def test_save_and_load_baseline(tmp_path):
    baseline_file = tmp_path / "baseline.json"

    snapshot = {"file1.txt": "abc123"}

    save_baseline(snapshot, baseline_file)
    loaded = load_baseline(baseline_file)

    assert loaded == snapshot


def test_added_file(tmp_path):
    folder = tmp_path / "test_folder"
    folder.mkdir()

    baseline_file = tmp_path / "baseline.json"

    save_baseline({}, baseline_file)

    (folder / "new.txt").write_text("New file")

    result = check_changes(folder, baseline_file)

    assert result["added"] == {"new.txt"}
    assert not result["modified"]
    assert not result["deleted"]


def test_modified_file(tmp_path):
    folder = tmp_path / "test_folder"
    folder.mkdir()

    file = folder / "file1.txt"
    file.write_text("Original content")

    baseline_file = tmp_path / "baseline.json"
    save_baseline(build_snapshot(folder), baseline_file)

    file.write_text("Modified content")

    result = check_changes(folder, baseline_file)

    assert result["modified"] == {"file1.txt"}


def test_deleted_file(tmp_path):
    folder = tmp_path / "test_folder"
    folder.mkdir()

    file = folder / "file1.txt"
    file.write_text("Content")

    baseline_file = tmp_path / "baseline.json"
    save_baseline(build_snapshot(folder), baseline_file)

    file.unlink()

    result = check_changes(folder, baseline_file)

    assert result["deleted"] == {"file1.txt"}


def test_unchanged_files(tmp_path):
    folder = tmp_path / "test_folder"
    folder.mkdir()

    file = folder / "file1.txt"
    file.write_text("Unchanged content")

    baseline_file = tmp_path / "baseline.json"
    save_baseline(build_snapshot(folder), baseline_file)

    result = check_changes(folder, baseline_file)

    assert not result["added"]
    assert not result["modified"]
    assert not result["deleted"]


# FileWatch – File Integrity Monitor

**A Python-based file integrity monitoring tool using cryptographic hashing and automated change detection.**

## Project Overview

FileWatch is a Python-based security tool designed to monitor file integrity by calculating and comparing cryptographic hashes.

The project was developed progressively over two weeks, starting with file hashing and evolving into a basic file integrity monitoring system capable of creating reference baselines and detecting file changes.

Using SHA-256 by default, FileWatch identifies modifications by comparing the current state of monitored files against a previously saved baseline.

SHA-1 is also supported for educational comparison.

## Features

### Week 1 – File Hashing and Integrity Verification

- Calculate SHA-256 hashes of files.
- Support SHA-1 as an alternative hashing algorithm.
- Read files in binary mode.
- Process files in 4096-byte chunks for efficient memory usage.
- Detect file modifications through hash comparison.
- Handle missing or unreadable files without crashing.

### Week 2 – Baseline and Change Detection

- Generate a baseline containing the hashes of monitored files.
- Store file paths and SHA-256 hashes in a JSON file.
- Load previously saved baselines for comparison.
- Recursively scan directories and their subdirectories.
- Detect newly added files.
- Identify modified files by comparing their hashes.
- Detect deleted files.
- Display a change detection report.
- Include automated tests using pytest.


## Week 3 – Continuous Monitoring and Logging

### Features implemented

- Continuous file system monitoring.
- Real-time detection of added, modified and deleted files.
- SHA-256 file integrity verification.
- Configurable ignore patterns using JSON.
- Logging system with timestamps.
- Error handling for inaccessible files.
- Colored terminal alerts.
- Graceful shutdown using Ctrl+C.

### Configuration

FileWatch uses a `config.json` file to define ignored files and directories.

Example:

{
    "ignore": [
        "*.tmp",
        "*.log",
        ".git",
        "__pycache__"
    ]
}

### Usage

Create a baseline:

```bash
python filewatch.py baseline
```

Check file changes:

```bash
python filewatch.py check
```

Start continuous monitoring:

```bash
python filewatch.py watch
```
## Technologies Used

- **Python 3** – Main programming language.
- **hashlib** – Cryptographic hashing.
- **pathlib** – File and directory management.
- **json** – Baseline storage and retrieval.
- **pytest** – Automated testing.

## Project Structure

```text
FileWatch/
├── test_folder/
│   ├── file1.txt
│   ├── file2.txt
│   ├── file3.txt
│   ├── file4.txt
│   └── file5.txt
├── Screenshots/
├── filewatch.py
├── test_filewatch.py
├── baseline.json
├── .gitignore
└── README.md
```

## Installation and Usage

### 1. Clone the repository

```bash
git clone https://github.com/salimatawele/FileWatch.git
```

### 2. Navigate to the project directory

```bash
cd FileWatch
```

### 3. Create a baseline

Generate a reference snapshot of all monitored files:

```bash
python filewatch.py baseline
```

The hashes and relative file paths are saved in `baseline.json`.

### 4. Detect file changes

Compare the current state of the monitored directory against the saved baseline:

```bash
python filewatch.py check
```

FileWatch reports three categories of changes:

- **Added:** Files that were not present in the baseline.
- **Modified:** Files whose current hashes differ from their baseline hashes.
- **Deleted:** Files that existed in the baseline but are no longer present.

### 5. Run automated tests

Install pytest if necessary:

```bash
python -m pip install pytest
```

Execute the test suite:

```bash
python -m pytest -v
```

The project includes seven automated tests covering hashing, snapshot creation, baseline storage, and file change detection.


## Week 4 - Integrity Report and Dashboard

### Overview

Week 4 focuses on log analysis, integrity reporting, and data visualization.

A Streamlit dashboard was developed to provide a visual overview of file integrity events detected by FileWatch.

### New Features

- Parsed filewatch.log to extract file integrity events.
- Displayed the latest file changes.
- Added event counters for added, modified, and deleted files.
- Visualized event distribution and monitoring history.
- Generated Markdown integrity reports.
- Added a report download feature.

### Dashboard

The dashboard provides:
- Total number of detected events.
- Added, modified, and deleted file counters.
- Event distribution visualization.
- Timeline of file changes.
- Recent file change history.

### Screenshots

#### Dashboard Overview

![Dashboard Overview](Screenshots/week4_dashboard.png)

#### File Change History

![File Change History](Screenshots/week4_events.png)

#### Integrity Report

![Integrity Report](Screenshots/week4_report.png)

### Installation and Usage

Install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

Launch the dashboard:

```bash
streamlit run dashboard.py
```

Generate an integrity report:

```bash
python report.py
```

The generated report is saved as `integrity_report.md`.

### Security Limitations and Mitigations

1. **Baseline file tampering**

   The baseline is stored locally in JSON format. An attacker with sufficient access could modify both monitored files and the baseline.

   Mitigation: Store baseline backups in a separate, access-controlled location and restrict write permissions.

2. **Monitoring interruption**

   FileWatch cannot detect changes that occur while the monitoring process is stopped.

   Mitigation: Run the monitoring process continuously and perform integrity checks after restarting it.

3. **Log file tampering**

   An attacker with write access could modify or delete `filewatch.log`, affecting the accuracy of generated reports.

   Mitigation: Restrict access to log files and consider storing copies on a separate, protected logging server.

4. **Repeated modification events**

   A single file may generate multiple modification events. These events are counted individually and are not automatically deduplicated.

   Mitigation: Analyze event frequency and consider event aggregation for larger monitoring environments.

### Ethical Considerations

FileWatch should only be used to monitor files and directories that you own or are explicitly authorized to monitor.

## Choosing a Hashing Algorithm

The default algorithm is SHA-256.

In `filewatch.py`, the algorithm can be configured using:

```python
ALGORITHM = "sha256"
```

For educational comparison, SHA-1 is also supported:

```python
ALGORITHM = "sha1"
```

SHA-1 has known collision vulnerabilities and is not recommended for security-sensitive applications. SHA-256 offers stronger collision resistance and is the preferred algorithm for this project.

## Why File Integrity Monitoring Matters

File integrity monitoring is an important component of cybersecurity.

It helps identify unexpected changes to files that may indicate unauthorized modifications, suspicious activity, or potential security incidents.

By comparing cryptographic hashes against a trusted baseline, FileWatch demonstrates a fundamental technique used in security monitoring systems.

## Ethical and Legal Considerations

Only monitor files, folders, and systems that you own or have explicit permission to access.

This project is intended for educational purposes and authorized file integrity monitoring.

## Learning Outcomes

Through this two-week project, I gained practical experience in:

- Understanding cryptographic hashing and file integrity.
- Using Python's `hashlib` and `pathlib` libraries.
- Reading files in binary mode and processing data in chunks.
- Creating and managing file integrity baselines.
- Storing and retrieving data using JSON.
- Detecting added, modified, and deleted files.
- Implementing recursive directory scanning.
- Writing and executing automated tests with pytest.
- Understanding the role of file integrity monitoring in cybersecurity.

## Project Information

## Internship

This project was built during the remote [cybersecurity internship](https://www.skill-me-intern.in/internships/cybersecurity?utm_source=github&utm_medium=readme&utm_campaign=project_readme) at [SkillMe](https://www.skill-me-intern.in/?utm_source=github&utm_medium=readme). Each weekly milestone was reviewed and approved by the SkillMe team.

[![SkillMe cybersecurity internship](https://img.shields.io/static/v1?label=SkillMe&message=cybersecurity%20internship&color=4f46e5)](https://www.skill-me-intern.in/portfolio.html?student_id=2636)

Verified Proof of Work: https://www.skill-me-intern.in/portfolio.html?student_id=2636

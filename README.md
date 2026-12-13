# FileWatch -- File Integrity Monitor
Python-based SHA-256 File Integrity Monitor

## Project Overview

FileWatch is a Python-based file integrity monitoring tool that
calculates cryptographic hashes to detect changes in files.

It uses SHA-256 by default and also supports SHA-1 for educational
comparison.

## Features

-   Calculate SHA-256 hashes of files.
-   Support SHA-1 as an alternative hashing algorithm.
-   Read files in binary mode.
-   Process files in 4096-byte chunks.
-   Detect file modifications through hash comparison.
-   Handle missing or unreadable files without crashing.

## Technologies Used

-   Python 3
-   `hashlib`
-   `pathlib`

## Project Structure

``` text
FileWatch/
├── test_folder/
│   ├── file1.txt
│   ├── file2.txt
│   ├── file3.txt
│   ├── file4.txt
│   └── file5.txt
├── filewatch.py
└── README.md
```

## How to Run

1.  Clone the repository.
2.  Open the project folder in a terminal.
3.  Run the script:

``` bash
python filewatch.py
```

## Choosing a Hashing Algorithm

The default algorithm is SHA-256. In `filewatch.py`, set:

``` python
ALGORITHM = "sha256"
```

To use SHA-1 for comparison, change it to:

``` python
ALGORITHM = "sha1"
```

## Why SHA-256 Is Preferred

SHA-1 has known collision vulnerabilities and is not recommended for
security-sensitive applications. SHA-256 provides stronger collision
resistance and is the preferred option in this project for modern
file-integrity checks.

SHA-1 is included only for educational comparison.

## Ethical and Legal Considerations

Only monitor files, folders, and systems that you own or have explicit
permission to access. Scanning or attacking systems without
authorization may be illegal.

This tool is intended for use with your own test folder or other folders
you are explicitly authorized to monitor.

## Learning Outcomes

-   Understanding cryptographic hashing.
-   Using Python's `hashlib` library.
-   Reading files in binary mode.
-   Understanding file integrity monitoring.
-   Handling file access errors.
-   Comparing SHA-1 and SHA-256.

**Project:** FileWatch -- File Integrity Monitor\
**Category:** Cybersecurity / Python\
**Level:** Beginner﻿

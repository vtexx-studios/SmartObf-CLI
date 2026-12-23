# SmartObf-CLI

### A Smart File Obfuscation & Deobfuscation Tool

**Developed by Vtexx-Studios**

[![Python](https://img.shields.io/badge/Python-3.x-blue?style=for-the-badge&logo=python)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows-blue?style=for-the-badge&logo=windows)](https://www.microsoft.com/windows)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)
[![Release](https://img.shields.io/github/v/release/vtexx-studios/SmartObf-CLI?style=for-the-badge)](https://github.com/vtexx-studios/SmartObf-CLI/releases)

---

## About

SmartObf-CLI is a Python-based command-line tool for file obfuscation and deobfuscation.

It is designed to process both text and binary files with automatic encoding, compression and file restoration.

## Features

- Automatic Obfuscation
- Advanced Obfuscation
- File Deobfuscation
- Binary and Text File Support
- ZLIB Compression
- Base85 Encoding
- Optional Password Protection
- Batch Processing
- File Integrity Verification
- Automatic Output Naming
- Original File Preservation
- Progress Indicator

## Screenshots

![SmartObf-CLI Screenshot](assets/screenshot.png)

## Download

[![Download Latest Release](https://img.shields.io/badge/Download-Latest%20Release-brightgreen?style=for-the-badge&logo=github)](https://github.com/vtexx-studios/SmartObf-CLI/releases/latest)

Download the latest version from the [Releases page](https://github.com/vtexx-studios/SmartObf-CLI/releases).

## Installation

### Windows Executable

1. Go to the [Releases](https://github.com/vtexx-studios/SmartObf-CLI/releases) page.
2. Download `SmartObf-CLI.exe`.
3. Run the executable.

### Python Installation

Clone the repository:

```bash
git clone https://github.com/vtexx-studios/SmartObf-CLI.git
```

Enter the project directory:

```bash
cd SmartObf-CLI
```

Run the program:

```bash
python SmartObf-CLI.py
```

## Usage

1. Launch SmartObf-CLI.
2. Select an operation.
3. Choose your input file.
4. Configure the available options.
5. Wait for the process to finish.
6. Find your output file.

## Output Formats

SmartObf-CLI supports two output naming formats:

- `example_obf.dll`
- `example.dll.smartobf`

Your original file is preserved.

**Important:** Obfuscation packages file data. It does not make an obfuscated DLL or EXE directly executable. Deobfuscate it before using it.

## Security

Optional password protection is experimental and uses a custom, unaudited construction. Do not use it as the sole protection for sensitive data.

## License

This project is licensed under the MIT License.

## Developer

**Vtexx-Studios**

[GitHub Profile](https://github.com/vtexx-studios)

---

*Made with Python by Vtexx-Studios.*

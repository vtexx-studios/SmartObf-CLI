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

It supports text and binary files, with automatic compression, encoding, optional password protection, and file integrity verification.

## Features

- Automatic Obfuscation
- Advanced Obfuscation
- File Deobfuscation
- Binary and Text File Support
- ZLIB Compression
- Base85 Encoding
- Optional Password Protection
- AES-256-GCM Authenticated Encryption (v1.1)
- PBKDF2-HMAC-SHA256 Key Derivation
- Batch Processing
- File Integrity Verification
- Automatic Output Naming
- Original File Preservation
- Progress Indicator
- Legacy v1.0 Package Restoration

## Screenshots

![SmartObf-CLI Screenshot](assets/screenshot.png)

## Download

[![Download Latest Release](https://img.shields.io/badge/Download-Latest%20Release-brightgreen?style=for-the-badge&logo=github)](https://github.com/vtexx-studios/SmartObf-CLI/releases/latest)

Download the latest version from the [Releases page](https://github.com/vtexx-studios/SmartObf-CLI/releases).

## Installation

### Windows Executable

1. Visit the [Releases](https://github.com/vtexx-studios/SmartObf-CLI/releases) page.
2. Download `SmartObf-CLI.exe`.
3. Run the executable.

### Python Installation

**Requirements:**
- Python 3.10 or newer
- Dependencies listed in `requirements.txt`

Clone the repository:

```bash
git clone https://github.com/vtexx-studios/SmartObf-CLI.git
```

Enter the project directory:

```bash
cd SmartObf-CLI
```

Install dependencies:

```bash
py -m pip install -r requirements.txt
```

Run the program:

```bash
py SmartObf-CLI.py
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

**Important:** SmartObf-CLI creates data packages. It does not directly obfuscate or modify executable code, and packaged DLL or EXE files are not directly runnable. Restore the original file before using it.

## Security

SmartObf-CLI v1.1 uses AES-256-GCM authenticated encryption for password-protected packages, with PBKDF2-HMAC-SHA256 for key derivation.

Each package uses a randomly generated salt and nonce. Authentication helps detect unauthorized changes to encrypted package data.

Legacy v1.0 packages use an older custom protection method and are supported for backward compatibility. This legacy method should not be considered secure for protecting sensitive information.

Although v1.1 uses established cryptographic primitives, the application itself has not undergone an independent security audit. Keep backups of important files and use strong passwords.

## License

This project is licensed under the MIT License. See the `LICENSE` file for details.

## Developer

**Vtexx-Studios**

[GitHub Profile](https://github.com/vtexx-studios)

[SmartObf-CLI Repository](https://github.com/vtexx-studios/SmartObf-CLI)

---

*Made with Python by Vtexx-Studios.*

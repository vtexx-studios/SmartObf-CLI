# SmartObf-CLI

\<p align="center">
&#x20; \<b>A Smart File Obfuscation & Deobfuscation Tool\</b>\<br>
&#x20; Developed by \<b>Vtexx-Studios\</b>
\</p>

\<p align="center">
&#x20; \<a href="[https://github.com/vtexx-studios/SmartObf-CLI/releases/latest](https://github.com/vtexx-studios/SmartObf-CLI/releases/latest)">
&#x20;   \<img src="[https://img.shields.io/github/v/release/vtexx-studios/SmartObf-CLI?style=for-the-badge&color=blue](https://img.shields.io/github/v/release/vtexx-studios/SmartObf-CLI?style=for-the-badge\&color=blue)" alt="Latest Release">
&#x20; \</a>
&#x20; \<img src="[https://img.shields.io/badge/Python-3.x-blue?style=for-the-badge&logo=python](https://img.shields.io/badge/Python-3.x-blue?style=for-the-badge\&logo=python)" alt="Python">
&#x20; \<img src="[https://img.shields.io/badge/Platform-Windows-lightgrey?style=for-the-badge&logo=windows](https://img.shields.io/badge/Platform-Windows-lightgrey?style=for-the-badge\&logo=windows)" alt="Platform">
&#x20; \<img src="[https://img.shields.io/badge/License-MIT-green?style=for-the-badge](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)" alt="License">
\</p>

---

## Overview

**SmartObf-CLI** is a Python-based command-line tool designed to obfuscate and restore files using automatic encoding and compression methods.

It supports binary and text files, optional password protection, batch processing, file verification and automatic output generation.

## Screenshots

\<p align="center">
&#x20; \<img src="assets/screenshot.png" alt="SmartObf-CLI Screenshot" width="800">
\</p>

## Features

- Automatic obfuscation mode
- Manual obfuscation and deobfuscation
- Support for text and binary files
- ZLIB compression and Base85 encoding
- Optional password protection
- Batch file processing
- File integrity verification
- Automatic output naming
- Original files are never overwritten
- Progress indicators
- File information

## Download

\<p align="center">
&#x20; \<a href="[https://github.com/vtexx-studios/SmartObf-CLI/releases/latest](https://github.com/vtexx-studios/SmartObf-CLI/releases/latest)">
&#x20;   \<img src="[https://img.shields.io/badge/DOWNLOAD-LATEST%20RELEASE-success?style=for-the-badge&logo=github](https://img.shields.io/badge/DOWNLOAD-LATEST%20RELEASE-success?style=for-the-badge\&logo=github)" alt="Download Latest Release">
&#x20; \</a>
\</p>

Download the latest Windows executable from the **Releases** section.

## Installation

### Option 1 — Windows executable

1. Open the [Releases](https://github.com/vtexx-studios/SmartObf-CLI/releases) page.
2. Download `SmartObf-CLI.exe`.
3. Run the executable.

### Option 2 — Run with Python

Clone the repository:

```bash
git clone https://github.com/vtexx-studios/SmartObf-CLI.git
cd SmartObf-CLI
```

Run the program:

```bash
python SmartObf-CLI.py
```

## Usage

1. Start SmartObf-CLI.
2. Select an operation from the menu.
3. Choose the file or files.
4. Configure the available options.
5. Wait for the operation to finish.
6. Find the generated output in the selected location.

## Output Formats

SmartObf-CLI supports two output naming styles:

- `example_obf.dll`
- `example.dll.smartobf`

The original input file is preserved.

**Note:** Obfuscation packages a file's bytes. It does not turn an obfuscated DLL or EXE into a directly executable protected program. Restore the original file before using it.

## Security Notice

Password protection is implemented using a custom construction and has not been independently audited. Do not rely on it to protect highly sensitive or valuable data.

## License

This project is licensed under the MIT License.

## Developer

**Vtexx-Studios**

GitHub: [@vtexx-studios](https://github.com/vtexx-studios)

---

\<p align="center">   Made with Python by \<b>Vtexx-Studios\</b> \</p>

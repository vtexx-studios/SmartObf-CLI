
import os
import re
import sys
import time
import zlib
import base64
import ast
import tkinter as tk
import hashlib
import hmac
import secrets
import json
import struct
import tempfile
import getpass

from tkinter import filedialog

try:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
except ImportError:
    AESGCM = None

# =====================================================
# SmartObf-CLI v1.1
# Developed by Vtexx-Studios
# =====================================================

VERSION = "1.1"
MAGIC = b"SMARTOBF-V1.1\x00"
LEGACY_MAGIC = b"SMARTOBF-V1\x00"
KDF_ITERATIONS = 310000
MAX_HEADER = 1024 * 1024
MAX_ORIGINAL_SIZE = 8 * 1024 * 1024 * 1024  # 8 GiB safety ceiling

XOR_KEY = b"Vtexx-Studios-SmartObf"

RESET = "\033[0m"
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
CYAN = "\033[96m"
MAGENTA = "\033[95m"
WHITE = "\033[97m"
BOLD = "\033[1m"

# =====================================================
# TERMINAL
# =====================================================

def clear():
    os.system("cls" if os.name == "nt" else "clear")


def banner():
    clear()

    print(CYAN + BOLD + r"""
   _____                      _    ____  ____   _____
  / ____|                    | |  / __ \|  _ \ |  ___|
 | (___  _ __ ___   __ _ _ __| |_| |  | | |_) || |__
  \___ \| '_ ` _ \ / _` | '__| __| |  | |  _ < |  __|
  ____) | | | | | | (_| | |  | |_| |__| | |_) || |
 |_____/|_| |_| |_|\__,_|_|   \__|\____/|____/ |_|  
""" + RESET)

    print(MAGENTA + BOLD +
          "             Developed by Vtexx-Studios" + RESET)
    print(CYAN + f"                  Version {VERSION}" + RESET)
    print(WHITE + "=" * 55 + RESET)


def progress(percent, status):
    width = 30
    percent = max(0, min(100, percent))
    filled = int(width * percent / 100)

    bar = GREEN + "█" * filled + RESET
    bar += WHITE + "░" * (width - filled) + RESET

    print(
        f"\r{CYAN}[{bar}{CYAN}] "
        f"{percent:3d}% | {YELLOW}{status}{RESET}",
        end="",
        flush=True
    )

    if percent >= 100:
        print()


def animate(status):
    for i in range(0, 101, 10):
        progress(i, status)
        time.sleep(0.01)


# =====================================================
# FILE SELECTOR
# =====================================================

def select_files(multiple=True, title="SmartObf File Selector"):
    root = tk.Tk()
    root.withdraw()

    root.attributes("-topmost", True)
    root.lift()
    root.focus_force()

    try:
        if multiple:
            result = filedialog.askopenfilenames(
                parent=root,
                title=title,
                filetypes=[
                    ("All Files", "*.*"),
                    ("SmartObf Files", "*.smartobf")
                ]
            )
            return list(result)

        result = filedialog.askopenfilename(
            parent=root,
            title=title,
            filetypes=[
                ("All Files", "*.*"),
                ("SmartObf Files", "*.smartobf")
            ]
        )

        return [result] if result else []

    finally:
        root.destroy()


# =====================================================
# SAFE OUTPUT MANAGEMENT
# =====================================================

def unique_path(path):
    if not os.path.exists(path):
        return path

    directory = os.path.dirname(path)
    filename = os.path.basename(path)

    stem, ext = os.path.splitext(filename)

    counter = 1

    while True:
        candidate = os.path.join(
            directory,
            f"{stem}_{counter}{ext}"
        )

        if not os.path.exists(candidate):
            return candidate

        counter += 1


def safe_write(path, data):
    """
    Writes a new output file.
    Never modifies the source file.
    """

    path = unique_path(path)
    directory = os.path.dirname(path) or "."

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="wb",
            prefix=".smartobf_",
            suffix=".tmp",
            dir=directory,
            delete=False
        ) as temp:

            temp_path = temp.name

            temp.write(data)
            temp.flush()
            os.fsync(temp.fileno())

        os.replace(temp_path, path)

        return path

    except Exception:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)

        raise


# =====================================================
# CRYPTOGRAPHIC HELPERS
# =====================================================

def derive_keys(password, salt):
    """
    Derives independent encryption and authentication keys.
    """

    material = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        KDF_ITERATIONS,
        dklen=64
    )

    return material[:32], material[32:]


def xor_stream(data, key, nonce):
    """
    HMAC-SHA256 counter-mode byte stream transformation.
    This is a custom construction, not a standardized cipher.
    """

    result = bytearray(len(data))
    offset = 0
    counter = 0

    while offset < len(data):

        block = hmac.new(
            key,
            nonce + counter.to_bytes(8, "big"),
            hashlib.sha256
        ).digest()

        length = min(len(block), len(data) - offset)

        for i in range(length):
            result[offset + i] = data[offset + i] ^ block[i]

        offset += length
        counter += 1

    return bytes(result)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


# =====================================================
# V1.1 STANDARD CRYPTOGRAPHY
# =====================================================

def derive_aes_key(password, salt, iterations=KDF_ITERATIONS):
    return hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, iterations, dklen=32
    )


def encrypt_aes_gcm(data, password, metadata, associated_data):
    if AESGCM is None:
        raise RuntimeError(
            "Password protection requires 'cryptography'. "
            "Install it with: py -m pip install cryptography"
        )
    salt = bytes.fromhex(metadata["salt"])
    nonce = bytes.fromhex(metadata["nonce"])
    key = derive_aes_key(password, salt, metadata["kdf_iterations"])
    return AESGCM(key).encrypt(nonce, data, associated_data)


def decrypt_aes_gcm(ciphertext, password, metadata, associated_data):
    if AESGCM is None:
        raise RuntimeError(
            "Password protection requires 'cryptography'. "
            "Install it with: py -m pip install cryptography"
        )
    try:
        salt = bytes.fromhex(metadata["salt"])
        nonce = bytes.fromhex(metadata["nonce"])
        iterations = metadata["kdf_iterations"]
        if len(salt) != 16 or len(nonce) != 12:
            raise ValueError
        if not isinstance(iterations, int) or not 100000 <= iterations <= 2000000:
            raise ValueError
        key = derive_aes_key(password, salt, iterations)
        return AESGCM(key).decrypt(nonce, ciphertext, associated_data)
    except (KeyError, TypeError, ValueError):
        raise ValueError("Invalid cryptographic metadata.")
    except Exception:
        raise ValueError("Wrong password or corrupted file.")


# =====================================================
# AUTOMATIC LAYER SELECTION
# =====================================================

def transform_data(data, password=None):
    """Compress when useful, then encrypt with AES-GCM or encode with Base85."""
    layers = []
    payload = data
    compressed = zlib.compress(data, 9)
    if len(compressed) < len(data) * 0.95:
        payload = compressed
        layers.append("zlib")

    metadata = {
        "version": VERSION,
        "original_size": len(data),
        "sha256": sha256(data),
        "layers": layers,
        "encrypted": bool(password),
        "original_name": ""
    }

    if password:
        if AESGCM is None:
            raise RuntimeError(
                "Password protection requires 'cryptography'. "
                "Install it with: py -m pip install cryptography"
            )
        metadata.update({
            "salt": secrets.token_bytes(16).hex(),
            "nonce": secrets.token_bytes(12).hex(),
            "kdf_iterations": KDF_ITERATIONS,
            "cipher": "AES-256-GCM"
        })
        metadata["layers"].append("aes-256-gcm")
    else:
        payload = base64.b85encode(payload)
        metadata["layers"].append("base85")

    return payload, metadata, None


# =====================================================
# PACKAGE CREATION
# =====================================================

def create_package(data, original_name, password=None):
    payload, metadata, _ = transform_data(data, password)
    metadata["original_name"] = os.path.basename(original_name)
    header = json.dumps(
        metadata, separators=(",", ":"), ensure_ascii=True
    ).encode("utf-8")
    if len(header) > MAX_HEADER:
        raise ValueError("Metadata header is too large.")

    header_prefix = MAGIC + struct.pack(">I", len(header)) + header
    if password:
        payload = encrypt_aes_gcm(payload, password, metadata, header_prefix)
    return header_prefix + payload


# =====================================================
# PACKAGE READER
# =====================================================

def read_package(package):
    if package.startswith(MAGIC):
        magic, expected_version = MAGIC, "1.1"
    elif package.startswith(LEGACY_MAGIC):
        magic, expected_version = LEGACY_MAGIC, "1.0"
    else:
        raise ValueError("Not a valid SmartObf package.")

    offset = len(magic)
    if len(package) < offset + 4:
        raise ValueError("Incomplete package.")
    header_size = struct.unpack(">I", package[offset:offset + 4])[0]
    if header_size <= 0 or header_size > MAX_HEADER:
        raise ValueError("Invalid metadata size.")

    header_start = offset + 4
    payload_start = header_start + header_size
    if len(package) < payload_start:
        raise ValueError("Incomplete metadata.")
    try:
        metadata = json.loads(package[header_start:payload_start].decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise ValueError("Invalid metadata.")

    if not isinstance(metadata, dict):
        raise ValueError("Invalid metadata structure.")
    if metadata.get("version") != expected_version:
        raise ValueError("Package version/header mismatch.")

    layers = metadata.get("layers")
    if not isinstance(layers, list) or not all(isinstance(x, str) for x in layers):
        raise ValueError("Invalid layer configuration.")
    allowed_layers = {"zlib", "base85", "aes-256-gcm", "hmac-stream-v1"}
    if len(layers) != len(set(layers)) or any(x not in allowed_layers for x in layers):
        raise ValueError("Unsupported or duplicate transformation layer.")
    if type(metadata.get("original_size")) is not int:
        raise ValueError("Invalid original size.")
    if not 0 <= metadata["original_size"] <= MAX_ORIGINAL_SIZE:
        raise ValueError("Original file size is outside the supported safety limit.")
    if not isinstance(metadata.get("encrypted"), bool):
        raise ValueError("Invalid encryption metadata.")
    if not isinstance(metadata.get("original_name"), str):
        raise ValueError("Invalid original filename metadata.")
    digest = metadata.get("sha256")
    if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
        raise ValueError("Invalid SHA-256 metadata.")

    encrypted = metadata["encrypted"]
    if encrypted:
        expected_layer = "aes-256-gcm" if expected_version == "1.1" else "hmac-stream-v1"
        if expected_layer not in layers or "base85" in layers:
            raise ValueError("Inconsistent encryption layers.")
    elif "aes-256-gcm" in layers or "hmac-stream-v1" in layers or "base85" not in layers:
        raise ValueError("Inconsistent unencrypted layers.")

    return metadata, package[:payload_start], package[payload_start:]


# =====================================================
# DECODE AND AUTHENTICATE
# =====================================================

def decode_package(package, password=None):
    metadata, signed_header, payload = read_package(package)
    layers = metadata["layers"]
    encrypted = metadata["encrypted"]

    if encrypted:
        if not password:
            raise ValueError("Password required.")

        if metadata["version"] == "1.1":
            if "aes-256-gcm" not in layers:
                raise ValueError("Missing AES-GCM encryption layer.")
            payload = decrypt_aes_gcm(payload, password, metadata, signed_header)
        else:
            # Legacy v1.0 compatibility.
            if len(payload) < 32:
                raise ValueError("Missing authentication tag.")
            try:
                salt = bytes.fromhex(metadata["salt"])
                nonce = bytes.fromhex(metadata["nonce"])
                iterations = metadata["kdf_iterations"]
            except (KeyError, ValueError, TypeError):
                raise ValueError("Invalid cryptographic metadata.")
            if len(salt) != 16 or len(nonce) != 16 or iterations != KDF_ITERATIONS:
                raise ValueError("Invalid cryptographic parameters.")
            if "hmac-stream-v1" not in layers:
                raise ValueError("Missing legacy encryption layer.")
            enc_key, mac_key = derive_keys(password, salt)
            ciphertext, received_tag = payload[:-32], payload[-32:]
            expected_tag = hmac.new(
                mac_key, signed_header + ciphertext, hashlib.sha256
            ).digest()
            if not hmac.compare_digest(received_tag, expected_tag):
                raise ValueError("Wrong password or corrupted file.")
            payload = xor_stream(ciphertext, enc_key, nonce)
    elif password:
        print(YELLOW + "[!] This package has no password." + RESET)

    for layer in reversed(layers):
        if layer in ("aes-256-gcm", "hmac-stream-v1"):
            continue
        elif layer == "base85":
            try:
                payload = base64.b85decode(payload)
            except Exception:
                raise ValueError("Invalid Base85 data.")
        elif layer == "zlib":
            try:
                # Never allow compressed input to expand beyond the declared
                # original size (plus one byte to detect an overrun).
                expected_size = metadata["original_size"]
                decompressor = zlib.decompressobj()
                expanded = decompressor.decompress(payload, expected_size + 1)
                if len(expanded) > expected_size:
                    raise ValueError("Compressed data exceeds the declared original size.")
                if decompressor.unconsumed_tail:
                    raise ValueError("Compressed data exceeds the declared original size.")
                if not decompressor.eof or decompressor.unused_data:
                    raise ValueError("Compressed data is incomplete or contains trailing data.")
                payload = expanded
            except zlib.error:
                raise ValueError("Compressed data is corrupted.")
        else:
            raise ValueError("Unknown transformation layer.")

    if len(payload) != metadata["original_size"]:
        raise ValueError("Original file size mismatch.")
    if sha256(payload) != metadata["sha256"]:
        raise ValueError("SHA-256 verification failed.")
    return payload, metadata


# =====================================================
# PASSWORD INPUT
# =====================================================

def ask_password():

    answer = input(
        YELLOW + "\nEnable password protection? [y/N]: " + RESET
    ).strip().lower()

    if answer not in ("y", "yes"):
        return None

    while True:

        first = getpass.getpass("Enter password: ")

        if len(first) < 8:
            print(RED + "Minimum password length: 8 characters." + RESET)
            continue

        second = getpass.getpass("Confirm password: ")

        if first != second:
            print(RED + "Passwords do not match." + RESET)
            continue

        return first


def ask_output_mode(default="both"):

    print("\nOutput format:")
    print("[1] Original extension (game_obf.dll)")
    print("[2] SmartObf extension (game.dll.smartobf)")
    print("[3] Both")

    choice = input(
        YELLOW + f"Select [1/2/3, default 3]: " + RESET
    ).strip()

    return {
        "1": "original",
        "2": "smartobf",
        "3": "both",
        "": default
    }.get(choice, default)


def read_file_with_progress(path, chunk_size=1024 * 1024):
    total = os.path.getsize(path)
    chunks = []
    read_total = 0
    with open(path, "rb") as file:
        while True:
            chunk = file.read(chunk_size)
            if not chunk:
                break
            chunks.append(chunk)
            read_total += len(chunk)
            progress(100 if total == 0 else int(read_total * 100 / total), "Reading source")
    if total == 0:
        progress(100, "Reading empty source")
    return b"".join(chunks)


# =====================================================
# OBFUSCATION
# =====================================================

def output_names(path, mode):

    directory = os.path.dirname(path)
    filename = os.path.basename(path)

    stem, ext = os.path.splitext(filename)

    names = []

    if mode in ("original", "both"):
        names.append(
            os.path.join(directory, f"{stem}_obf{ext}")
        )

    if mode in ("smartobf", "both"):
        names.append(
            os.path.join(directory, filename + ".smartobf")
        )

    return names


def obfuscate_file(path, password=None, mode="both"):

    start = time.time()

    print(CYAN + f"\n[+] Processing: {path}" + RESET)

    original = read_file_with_progress(path)

    package = create_package(
        original,
        os.path.basename(path),
        password
    )

    progress(55, "Applying automatic layers")

    outputs = output_names(path, mode)
    created = []

    for target in outputs:

        result = safe_write(target, package)
        created.append(result)

    progress(100, "Writing completed")

    elapsed = time.time() - start

    print(GREEN + "\n[+] OBFUSCATION SUCCESS!" + RESET)
    print(WHITE + f"[+] Original size: {len(original)} bytes")
    print(f"[+] Package size: {len(package)} bytes")
    print(f"[+] Password: {'Enabled' if password else 'Disabled'}")
    print(f"[+] SHA-256: {sha256(original)}")

    for output in created:
        print(f"[+] Output: {output}")

    print(f"[+] Time: {elapsed:.3f} seconds" + RESET)


# =====================================================
# DEOBFUSCATION
# =====================================================

def deobfuscate_file(path):

    start = time.time()

    print(CYAN + f"\n[+] Reading package: {path}" + RESET)

    with open(path, "rb") as file:
        package = file.read()

    progress(15, "Reading package")

    # Read metadata to determine whether a password is needed.
    metadata, _, _ = read_package(package)

    password = None

    if metadata.get("encrypted"):
        password = getpass.getpass("Package password: ")

    progress(35, "Authenticating package")

    restored, metadata = decode_package(
        package,
        password
    )

    progress(75, "Verifying SHA-256")

    stored_name = metadata.get("original_name", "")
    original_name = os.path.basename(stored_name.replace("\\", "/"))

    if not original_name or original_name in (".", ".."):
        original_name = "restored_file.bin"

    directory = os.path.dirname(path)

    target = os.path.join(
        directory,
        "restored_" + original_name
    )

    result = safe_write(target, restored)

    progress(100, "Restoration completed")

    elapsed = time.time() - start

    print(GREEN + "\n[+] DEOBFUSCATION SUCCESS!" + RESET)
    print(WHITE + f"[+] Restored: {result}")
    print(f"[+] Size: {len(restored)} bytes")
    print(f"[+] SHA-256: {sha256(restored)}")
    print(f"[+] Time: {elapsed:.3f} seconds" + RESET)

    # Optional Python syntax information.
    if original_name.lower().endswith(".py"):

        try:
            ast.parse(restored.decode("utf-8"))
            print(GREEN + "[+] Python syntax: VALID" + RESET)

        except (UnicodeDecodeError, SyntaxError):
            print(
                YELLOW +
                "[!] Python syntax warning; exact bytes restored."
                + RESET
            )


# =====================================================
# VERIFY MODE
# =====================================================

def verify_file(path):

    print(CYAN + f"\n[+] Verifying: {path}" + RESET)

    with open(path, "rb") as file:
        package = file.read()

    metadata, _, _ = read_package(package)

    password = None

    if metadata.get("encrypted"):
        password = getpass.getpass("Package password: ")

    restored, metadata = decode_package(package, password)

    print(GREEN + "\n[+] FILE VERIFIED!" + RESET)
    print(WHITE + f"[+] Original name: {metadata['original_name']}")
    print(f"[+] Original size: {len(restored)} bytes")
    print(f"[+] SHA-256: {sha256(restored)}")
    print(f"[+] Layers: {', '.join(metadata['layers'])}")
    print(f"[+] Password protection: {metadata['encrypted']}" + RESET)


def file_sha256(path, chunk_size=1024 * 1024):
    digest = hashlib.sha256()
    with open(path, "rb") as file:
        for chunk in iter(lambda: file.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


# =====================================================
# FILE INFORMATION
# =====================================================

def file_information(path):

    size = os.path.getsize(path)
    extension = os.path.splitext(path)[1]

    with open(path, "rb") as file:
        sample = file.read(4096)

    is_package = sample.startswith(MAGIC) or sample.startswith(LEGACY_MAGIC)

    print(CYAN + "\n========== FILE INFORMATION ==========" + RESET)
    print(WHITE + f"Name: {os.path.basename(path)}")
    print(f"Extension: {extension or 'None'}")
    print(f"Size: {size:,} bytes")
    print(f"SmartObf package: {'Yes' if is_package else 'No'}")

    if is_package:
        with open(path, "rb") as file:
            metadata, _, _ = read_package(file.read())

        print(f"Original name: {metadata['original_name']}")
        print(f"Encrypted: {metadata['encrypted']}")
        print(f"Layers: {', '.join(metadata['layers'])}")

    else:
        print(f"SHA-256: {file_sha256(path)}")

    print(WHITE + "=" * 40 + RESET)


# =====================================================
# BATCH PROCESSING
# =====================================================

def batch_processing():

    print(CYAN + "\n========== BATCH PROCESSING ==========" + RESET)
    print("[1] Obfuscate multiple files")
    print("[2] Deobfuscate multiple files")
    print("[3] Verify multiple packages")

    choice = input(
        YELLOW + "\nSelect operation: " + RESET
    ).strip()

    if choice not in ("1", "2", "3"):
        print(RED + "Invalid selection." + RESET)
        return

    files = select_files(
        multiple=True,
        title="Select multiple files"
    )

    if not files:
        print(RED + "No files selected." + RESET)
        return

    password = None
    mode = "both"

    if choice == "1":
        password = ask_password()
        mode = ask_output_mode()

    successes = 0
    failures = 0

    print(CYAN + f"\n[+] Selected files: {len(files)}" + RESET)

    for index, path in enumerate(files, 1):

        print(
            MAGENTA +
            f"\n========== FILE {index}/{len(files)} =========="
            + RESET
        )

        try:

            if choice == "1":
                obfuscate_file(path, password, mode)

            elif choice == "2":
                deobfuscate_file(path)

            else:
                verify_file(path)

            successes += 1

        except Exception as error:

            failures += 1

            print(RED + f"\n[-] FAILED: {error}" + RESET)

    print(CYAN + "\n========== BATCH REPORT ==========" + RESET)
    print(GREEN + f"Successful: {successes}" + RESET)
    print(RED + f"Failed: {failures}" + RESET)
    print(WHITE + f"Total: {len(files)}" + RESET)


# =====================================================
# AUTOMATIC OBFUSCATION
# =====================================================

def automatic_mode():

    files = select_files(
        multiple=True,
        title="Select files to obfuscate"
    )

    if not files:
        print(RED + "No files selected." + RESET)
        return

    password = ask_password()
    mode = ask_output_mode()

    for path in files:

        try:
            obfuscate_file(path, password, mode)

        except Exception as error:
            print(RED + f"\n[-] {path}: {error}" + RESET)


# =====================================================
# ADVANCED OBFUSCATION
# =====================================================

def advanced_mode():

    print(CYAN + "\n========== ADVANCED OBFUSCATION ==========" + RESET)

    print("Layer configuration: AUTO")
    print("Compression: Automatic")
    print("Integrity: SHA-256")
    print("Original protection: ENABLED")

    files = select_files(
        multiple=True,
        title="Select files for advanced obfuscation"
    )

    if not files:
        print(RED + "No files selected." + RESET)
        return

    password = ask_password()
    mode = ask_output_mode()

    for path in files:

        try:
            obfuscate_file(path, password, mode)

        except Exception as error:
            print(RED + f"\n[-] {error}" + RESET)


# =====================================================
# DEOBFUSCATION MENU
# =====================================================

def deobfuscation_mode():

    files = select_files(
        multiple=True,
        title="Select SmartObf packages to restore"
    )

    if not files:
        print(RED + "No files selected." + RESET)
        return

    for path in files:

        try:
            deobfuscate_file(path)

        except Exception as error:
            print(RED + f"\n[-] RESTORATION FAILED: {error}" + RESET)


# =====================================================
# VERIFY MENU
# =====================================================

def verification_mode():

    files = select_files(
        multiple=True,
        title="Select packages to verify"
    )

    if not files:
        print(RED + "No files selected." + RESET)
        return

    for path in files:

        try:
            verify_file(path)

        except Exception as error:
            print(RED + f"\n[-] VERIFICATION FAILED: {error}" + RESET)


# =====================================================
# WINDOWS DRAG-AND-DROP / ARGUMENT HANDLING
# =====================================================

def process_dropped_files(paths):
    """Process files passed by Windows drag-and-drop onto the EXE."""
    valid = []
    for item in paths:
        path = os.path.abspath(os.path.expandvars(os.path.expanduser(item.strip('"'))))
        if os.path.isfile(path):
            valid.append(path)
        else:
            print(YELLOW + f"[!] Skipped missing file: {path}" + RESET)

    if not valid:
        print(RED + "No valid files were supplied." + RESET)
        return

    print(CYAN + f"\n[+] Received {len(valid)} file(s) by drag-and-drop." + RESET)
    print("[1] Obfuscate")
    print("[2] Deobfuscate")
    print("[3] Verify package")
    print("[4] File information")
    action = input(YELLOW + "Select action: " + RESET).strip()

    password = ask_password() if action == "1" else None
    mode = ask_output_mode() if action == "1" else "both"

    succeeded = failed = 0
    for index, path in enumerate(valid, 1):
        print(MAGENTA + f"\n========== FILE {index}/{len(valid)} ==========" + RESET)
        try:
            if action == "1":
                obfuscate_file(path, password, mode)
            elif action == "2":
                deobfuscate_file(path)
            elif action == "3":
                verify_file(path)
            elif action == "4":
                file_information(path)
            else:
                print(RED + "Invalid action; no files were processed." + RESET)
                return
            succeeded += 1
        except Exception as error:
            failed += 1
            print(RED + f"[-] {path}: {error}" + RESET)

    print(CYAN + "\n========== DRAG-AND-DROP REPORT ==========" + RESET)
    print(GREEN + f"Successful: {succeeded}" + RESET)
    print(RED + f"Failed: {failed}" + RESET)


# =====================================================
# MAIN MENU
# =====================================================

def menu():

    while True:

        banner()

        print(CYAN + "\n             MAIN MENU\n" + RESET)

        print(GREEN + " [1] " + WHITE + "Automatic Obfuscation")
        print(GREEN + " [2] " + WHITE + "Advanced Obfuscation")
        print(GREEN + " [3] " + WHITE + "Deobfuscation")
        print(GREEN + " [4] " + WHITE + "Verify File")
        print(GREEN + " [5] " + WHITE + "File Information")
        print(GREEN + " [6] " + WHITE + "Batch Processing")
        print(GREEN + " [7] " + WHITE + "Settings")
        print(GREEN + " [8] " + WHITE + "Drag-and-drop help")
        print(RED + " [0] " + WHITE + "Exit")

        print(CYAN + "\n" + "=" * 55 + RESET)

        choice = input(
            YELLOW + "\nVtexx@SmartObf > " + RESET
        ).strip()

        try:

            if choice == "0":
                print(GREEN + "\nThank you for using SmartObf!" + RESET)
                print(MAGENTA + "Developed by Vtexx-Studios" + RESET)
                break

            elif choice == "1":
                automatic_mode()

            elif choice == "2":
                advanced_mode()

            elif choice == "3":
                deobfuscation_mode()

            elif choice == "4":
                verification_mode()

            elif choice == "5":

                files = select_files(multiple=True)

                for path in files:
                    file_information(path)

            elif choice == "6":
                batch_processing()

            elif choice == "8":
                print(YELLOW + "Drag one or more files onto SmartObf-CLI.exe." + RESET)

            elif choice == "7":

                print(CYAN + "\n========== SETTINGS ==========" + RESET)
                print("Version: " + VERSION)
                print("Package formats: v1.1 + legacy v1.0 restore")
                print("Password cipher: AES-256-GCM (v1.1)")
                print("Layer selection: AUTO")
                print("Output formats: BOTH")
                print("Batch processing: ENABLED")
                print("Original protection: ENABLED")
                print("External libraries: cryptography (password mode)")
                print("Note: DLL/EXE outputs are data packages, not directly runnable binaries.")

            else:
                print(RED + "\n[-] Invalid selection." + RESET)

        except Exception as error:
            print(RED + f"\n[-] ERROR: {error}" + RESET)

        input(
            YELLOW +
            "\nPress ENTER to return to main menu..."
            + RESET
        )


# =====================================================
# APPLICATION ENTRY
# =====================================================

if __name__ == "__main__":

    os.system("")
    if os.name == "nt":
        os.system("title SmartObf-CLI v1.1 | Vtexx-Studios")

    try:
        if len(sys.argv) > 1:
            process_dropped_files(sys.argv[1:])
        else:
            menu()

    except KeyboardInterrupt:
        print(RED + "\n\n[!] Application interrupted." + RESET)

    except Exception as error:
        print(RED + f"\n[FATAL ERROR] {error}" + RESET)

    finally:
        print(CYAN + "\nSmartObf-CLI v1.1 | Vtexx-Studios" + RESET)
        if len(sys.argv) > 1 and os.name == "nt":
            input("Press ENTER to close...")

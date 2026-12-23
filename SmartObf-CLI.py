
import os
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

# =====================================================
# SmartObf-CLI v1.0
# Developed by Vtexx-Studios
# =====================================================

VERSION = "1.0"
MAGIC = b"SMARTOBF-V1\x00"
KDF_ITERATIONS = 310000
MAX_HEADER = 1024 * 1024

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
   _____                      _    ____  ____
  / ____|                    | |  / __ \|  _ \
 | (___  _ __ ___   __ _ _ __| |_| |  | | |_) |
  \___ \| '_ ` _ \ / _` | '__| __| |  | |  _ <
  ____) | | | | | | (_| | |  | |_| |__| | |_) |
 |_____/|_| |_| |_|\__,_|_|   \__|\____/|____/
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
# AUTOMATIC LAYER SELECTION
# =====================================================

def transform_data(data, password=None):
    """
    Auto mode:
    1. Compress only if useful.
    2. Encrypt if password is supplied.
    3. Otherwise use Base85 encoding.
    """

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
        salt = secrets.token_bytes(16)
        nonce = secrets.token_bytes(16)

        enc_key, mac_key = derive_keys(password, salt)

        payload = xor_stream(payload, enc_key, nonce)

        metadata["salt"] = salt.hex()
        metadata["nonce"] = nonce.hex()
        metadata["kdf_iterations"] = KDF_ITERATIONS
        metadata["layers"].append("hmac-stream-v1")

    else:
        payload = base64.b85encode(payload)
        metadata["layers"].append("base85")

    return payload, metadata, mac_key if password else None


# =====================================================
# PACKAGE CREATION
# =====================================================

def create_package(data, original_name, password=None):

    payload, metadata, mac_key = transform_data(
        data,
        password
    )

    metadata["original_name"] = os.path.basename(original_name)

    header = json.dumps(
        metadata,
        separators=(",", ":"),
        ensure_ascii=True
    ).encode("utf-8")

    if len(header) > MAX_HEADER:
        raise ValueError("Metadata header is too large.")

    package = (
        MAGIC
        + struct.pack(">I", len(header))
        + header
        + payload
    )

    if password:
        tag = hmac.new(
            mac_key,
            package,
            hashlib.sha256
        ).digest()

        package += tag

    return package


# =====================================================
# PACKAGE READER
# =====================================================

def read_package(package):

    if not package.startswith(MAGIC):
        raise ValueError("Not a valid SmartObf v2 file.")

    offset = len(MAGIC)

    if len(package) < offset + 4:
        raise ValueError("Incomplete package.")

    header_size = struct.unpack(
        ">I",
        package[offset:offset + 4]
    )[0]

    if header_size <= 0 or header_size > MAX_HEADER:
        raise ValueError("Invalid metadata size.")

    header_start = offset + 4
    payload_start = header_start + header_size

    if len(package) < payload_start:
        raise ValueError("Incomplete metadata.")

    header_bytes = package[header_start:payload_start]

    try:
        metadata = json.loads(header_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise ValueError("Invalid metadata.")

    if metadata.get("version") != VERSION:
        raise ValueError("Unsupported SmartObf version.")

    if not isinstance(metadata.get("layers"), list):
        raise ValueError("Invalid layer configuration.")

    if not isinstance(metadata.get("original_size"), int):
        raise ValueError("Invalid original size.")

    if metadata["original_size"] < 0:
        raise ValueError("Invalid original size.")

    return metadata, package[:payload_start], package[payload_start:]


# =====================================================
# DECODE AND AUTHENTICATE
# =====================================================

def decode_package(package, password=None):

    metadata, signed_header, payload = read_package(package)

    encrypted = metadata.get("encrypted")

    if not isinstance(encrypted, bool):
        raise ValueError("Invalid encryption metadata.")

    layers = metadata["layers"]

    if encrypted:

        if not password:
            raise ValueError("Password required.")

        if len(payload) < 32:
            raise ValueError("Missing authentication tag.")

        try:
            salt = bytes.fromhex(metadata["salt"])
            nonce = bytes.fromhex(metadata["nonce"])
            iterations = metadata["kdf_iterations"]
        except (KeyError, ValueError, TypeError):
            raise ValueError("Invalid cryptographic metadata.")

        if len(salt) != 16 or len(nonce) != 16:
            raise ValueError("Invalid cryptographic parameters.")

        if iterations != KDF_ITERATIONS:
            raise ValueError("Unsupported KDF parameters.")

        if "hmac-stream-v1" not in layers:
            raise ValueError("Missing encryption layer.")

        enc_key, mac_key = derive_keys(password, salt)

        ciphertext = payload[:-32]
        received_tag = payload[-32:]

        expected_tag = hmac.new(
            mac_key,
            signed_header + ciphertext,
            hashlib.sha256
        ).digest()

        if not hmac.compare_digest(
            received_tag,
            expected_tag
        ):
            raise ValueError("Wrong password or corrupted file.")

        payload = xor_stream(ciphertext, enc_key, nonce)

    else:
        if password:
            print(YELLOW + "[!] This package has no password." + RESET)

    # Reverse transformations in reverse order.
    for layer in reversed(layers):

        if layer == "hmac-stream-v1":
            continue

        elif layer == "base85":
            payload = base64.b85decode(payload)

        elif layer == "zlib":
            payload = zlib.decompress(payload)

        else:
            raise ValueError("Unknown transformation layer.")

    # Exact byte-level integrity verification.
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

    with open(path, "rb") as file:
        original = file.read()

    progress(15, "Reading source")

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

    original_name = os.path.basename(
        metadata["original_name"]
    )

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


# =====================================================
# FILE INFORMATION
# =====================================================

def file_information(path):

    size = os.path.getsize(path)
    extension = os.path.splitext(path)[1]

    with open(path, "rb") as file:
        sample = file.read(4096)

    is_package = sample.startswith(MAGIC)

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
        print(f"SHA-256: {hashlib.sha256(sample).hexdigest()}")
        print(YELLOW + "Displayed hash is for the first 4096 bytes." + RESET)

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

            elif choice == "7":

                print(CYAN + "\n========== SETTINGS ==========" + RESET)
                print("Version: " + VERSION)
                print("Layer selection: AUTO")
                print("Output formats: BOTH")
                print("Batch processing: ENABLED")
                print("Original protection: ENABLED")
                print("External libraries: NONE")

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

    try:
        menu()

    except KeyboardInterrupt:
        print(RED + "\n\n[!] Application interrupted." + RESET)

    except Exception as error:
        print(RED + f"\n[FATAL ERROR] {error}" + RESET)

    finally:
        print(CYAN + "\nSmartObf-CLI | Vtexx-Studios" + RESET)

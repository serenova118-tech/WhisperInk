
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.exceptions import InvalidTag


ZERO_WIDTH_SPACE = "\u200b"
ZERO_WIDTH_JOINER = "\u200d"

MAGIC = (
    ZERO_WIDTH_SPACE + ZERO_WIDTH_JOINER +
    ZERO_WIDTH_SPACE + ZERO_WIDTH_JOINER
) * 8

# Encryption settings
SALT_SIZE = 16
NONCE_SIZE = 12
KEY_SIZE = 32
PBKDF2_ITERATIONS = 600000


def derive_key(password: str, salt: bytes) -> bytes:
    """Derive a 256-bit encryption key from the password."""

    if not password:
        raise ValueError("Password is required.")

    if len(password) < 8:
        raise ValueError("Password must contain at least 8 characters.")

    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=KEY_SIZE,
        salt=salt,
        iterations=PBKDF2_ITERATIONS
    )

    return kdf.derive(password.encode("utf-8"))


def encrypt_message(secret_message: str, password: str) -> bytes:
    """Encrypt a secret message using AES-256-GCM."""

    if not secret_message:
        raise ValueError("Secret message is required.")

    salt = os.urandom(SALT_SIZE)
    nonce = os.urandom(NONCE_SIZE)

    key = derive_key(password, salt)

    aes = AESGCM(key)

    ciphertext = aes.encrypt(
        nonce,
        secret_message.encode("utf-8"),
        None
    )

    # Format: salt + nonce + encrypted message
    return salt + nonce + ciphertext


def decrypt_message(encrypted_data: bytes, password: str) -> str:
    """Decrypt encrypted data using the supplied password."""

    minimum_size = SALT_SIZE + NONCE_SIZE + 16

    if len(encrypted_data) < minimum_size:
        raise ValueError("Encrypted data is incomplete or corrupted.")

    salt = encrypted_data[:SALT_SIZE]

    nonce = encrypted_data[
        SALT_SIZE:SALT_SIZE + NONCE_SIZE
    ]

    ciphertext = encrypted_data[
        SALT_SIZE + NONCE_SIZE:
    ]

    key = derive_key(password, salt)

    aes = AESGCM(key)

    try:
        decrypted = aes.decrypt(nonce, ciphertext, None)
        return decrypted.decode("utf-8")

    except InvalidTag:
        raise ValueError(
            "Incorrect password or encrypted data has been modified."
        )

    except UnicodeDecodeError:
        raise ValueError("Decrypted message is not valid UTF-8.")


def bytes_to_zero_width(data: bytes) -> str:
    """Convert bytes into invisible binary characters."""

    bits = "".join(f"{byte:08b}" for byte in data)

    return "".join(
        ZERO_WIDTH_SPACE if bit == "0" else ZERO_WIDTH_JOINER
        for bit in bits
    )


def zero_width_to_bytes(bits: str) -> bytes:
    """Convert invisible characters back into bytes."""

    # Convert invisible characters into 0s and 1s
    binary = "".join(
        "0" if ch == ZERO_WIDTH_SPACE else "1"
        for ch in bits
    )

    if len(binary) % 8 != 0:
        raise ValueError("Hidden data is incomplete or corrupted.")

    values = []

    for i in range(0, len(binary), 8):
        byte_bits = binary[i:i + 8]
        values.append(int(byte_bits, 2))

    return bytes(values)


def encode_message(
    public_message: str,
    secret_message: str,
    password: str
) -> str:
    """Encrypt a secret and hide it inside visible text."""

    encrypted_data = encrypt_message(secret_message, password)

    if len(encrypted_data) > 0xFFFFFFFF:
        raise ValueError("Secret message is too large.")

    length_header = len(encrypted_data).to_bytes(4, "big")

    hidden = (
        MAGIC
        + bytes_to_zero_width(length_header)
        + bytes_to_zero_width(encrypted_data)
    )

    return public_message + hidden


def decode_message(encoded_message: str, password: str) -> str:
    """Extract and decrypt the hidden secret."""

    hidden = "".join(
        ch for ch in encoded_message
        if ch in (ZERO_WIDTH_SPACE, ZERO_WIDTH_JOINER)
    )

    if not hidden.startswith(MAGIC):
        raise ValueError("No WhisperInk hidden message was found.")

    payload = hidden[len(MAGIC):]

    if len(payload) < 32:
        raise ValueError("Hidden message is incomplete.")

    length_bytes = zero_width_to_bytes(payload[:32])

    encrypted_length = int.from_bytes(length_bytes, "big")

    expected_bits = encrypted_length * 8
    data_bits = payload[32:]

    if len(data_bits) < expected_bits:
        raise ValueError("Hidden message appears truncated.")

    encrypted_data = zero_width_to_bytes(
        data_bits[:expected_bits]
    )

    return decrypt_message(encrypted_data, password)

# WhisperInk

**Secure Text Steganography Using Invisible Unicode Characters**

WhisperInk is a web-based text steganography application that conceals encrypted secret messages within ordinary text using invisible Unicode characters. It combines cryptographic protection with Unicode-based data hiding to provide a way to exchange hidden messages without changing the visible appearance of the cover text.

## Features

- **Encode:** Hide encrypted secret messages inside ordinary cover text.
- **Decode:** Extract and decrypt hidden messages using the correct password.
- **Privacy & Security Analyzer:** Scan text for invisible and zero-width Unicode characters that may indicate concealed information.
- **Password-Based Security:** Derive encryption keys using PBKDF2-HMAC-SHA256.
- **Authenticated Encryption:** Protect messages using AES-256-GCM.
- **Invisible Data Embedding:** Represent binary data using U+200B (Zero Width Space) and U+200D (Zero Width Joiner).

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, Flask |
| Encryption | AES-256-GCM |
| Key Derivation | PBKDF2-HMAC-SHA256 |
| Steganography | Unicode Zero-Width Characters |

## How It Works

1. Enter the cover text, secret message, and password.
2. Derive a cryptographic key using PBKDF2-HMAC-SHA256.
3. Encrypt the secret message using AES-256-GCM.
4. Convert the encrypted payload into binary data.
5. Map binary bits to invisible Unicode characters and embed them into the cover text.
6. Extract and decrypt the hidden message using the correct password.

The Privacy & Security Analyzer separately examines text for potentially suspicious invisible Unicode characters.

## Installation and Setup

1. Clone the repository:

   ```bash
   git clone https://github.com/serenova118-tech/WhisperInk
   ```

2. Navigate into the project:

   ```bash
   cd WhisperInk
   ```

3. Create and activate a virtual environment:

   ```bash
   python -m venv venv
   ```

   Windows:

   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

4. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

5. Start the Flask backend:

   ```bash
   python app.py
   ```

6. Open the frontend using your preferred local development server.

## Security Notes

- The application uses password-based key derivation and authenticated encryption.
- The correct password and intact embedded data are required for successful message recovery.
- Text processing platforms may remove or modify invisible Unicode characters, affecting extraction.
- The presence of invisible characters does not necessarily prove that a secret message exists.

## Project Status

Developed as an individual cybersecurity project.

## Author

Developed independently as a text steganography project.

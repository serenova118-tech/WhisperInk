
from flask import Flask, request, jsonify
from flask_cors import CORS

from steganography import encode_message, decode_message

app = Flask(__name__)
CORS(app)


@app.get("/")
def home():
    return jsonify({
        "status": "running",
        "service": "WhisperInk encrypted steganography API"
    })


@app.post("/encode")
def encode():
    data = request.get_json(silent=True) or {}

    public_message = data.get("public_message", "")
    secret_message = data.get("secret_message", "")
    password = data.get("password", "")

    if not isinstance(public_message, str) or not public_message.strip():
        return jsonify({
            "error": "Public message is required."
        }), 400

    if not isinstance(secret_message, str) or not secret_message:
        return jsonify({
            "error": "Secret message is required."
        }), 400

    if not isinstance(password, str) or not password:
        return jsonify({
            "error": "Password is required."
        }), 400

    try:
        encoded = encode_message(
            public_message,
            secret_message,
            password
        )

        return jsonify({
            "encoded_message": encoded,
            "visible_message": public_message,
            "secret_length": len(secret_message),
            "encryption": "AES-256-GCM"
        })

    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    except Exception:
        app.logger.exception("Encoding failed")
        return jsonify({
            "error": "An internal error occurred while encoding."
        }), 500


@app.post("/decode")
def decode():
    data = request.get_json(silent=True) or {}

    encoded_message = data.get("encoded_message", "")
    password = data.get("password", "")

    if not isinstance(encoded_message, str) or not encoded_message:
        return jsonify({
            "error": "Encoded message is required."
        }), 400

    if not isinstance(password, str) or not password:
        return jsonify({
            "error": "Password is required."
        }), 400

    try:
        secret = decode_message(
            encoded_message,
            password
        )

        return jsonify({
            "secret_message": secret,
            "encryption": "AES-256-GCM"
        })

    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    except Exception:
        app.logger.exception("Decoding failed")
        return jsonify({
            "error": "An internal error occurred while decoding."
        }), 500


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )

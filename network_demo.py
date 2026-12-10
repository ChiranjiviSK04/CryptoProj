
from flask import Flask, request, render_template_string
import hashlib
import hmac
import base64
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey
)
from cryptography.hazmat.primitives import serialization

app = Flask(__name__)

# Demo keys: the sender and receiver share this HMAC secret.
HMAC_KEY = b"cns-classroom-demo-secret"

# Demo signing key pair.
private_key = Ed25519PrivateKey.generate()
public_key = private_key.public_key()

PAGE = """
<!doctype html>
<html>
<head>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>CNS Message Tampering</title>
    <style>
        body { font-family: Arial; max-width: 650px; margin: 25px auto;
               padding: 15px; background: #f4f6f8; }
        h2 { color: #183153; }
        textarea, select, button {
            box-sizing: border-box; width: 100%; padding: 12px;
            margin: 8px 0; font-size: 16px;
        }
        button { background: #183153; color: white; border: 0;
                 border-radius: 6px; }
        .card { background: white; padding: 15px; border-radius: 8px;
                margin-top: 15px; overflow-wrap: anywhere; }
        code { overflow-wrap: anywhere; }
    </style>
</head>
<body>
    <h2>CNS: Message Tampering</h2>
    <p>Send a message from this device to the Mac server.</p>
    <form method="POST" action="/send">
        <label>Message</label>
        <textarea name="message" required>Meet me at 5 PM</textarea>
        <label>Protection method</label>
        <select name="method">
            <option value="hash">SHA-256 digest</option>
            <option value="hmac">HMAC-SHA-256</option>
            <option value="signature">Ed25519 digital signature</option>
        </select>
        <label>Network experiment</label>
        <select name="attack">
            <option value="no">No tampering</option>
            <option value="yes">Tamper with message in relay</option>
        </select>
        <button type="submit">Send Message</button>
    </form>
    {% if result %}
    <div class="card">
        <h3>Experiment Results</h3>
        {{ result|safe }}
    </div>
    {% endif %}
</body>
</html>
"""

@app.route("/", methods=["GET"])
def home():
    return render_template_string(PAGE, result="")

@app.route("/send", methods=["POST"])

def send():
    import html

    original = request.form.get("message", "")
    method = request.form.get("method", "hash")
    attack = request.form.get("attack", "no")

    # SENDER: Generate authentication data for the original message.
    if method == "hash":
        token = hashlib.sha256(original.encode()).hexdigest()
        label = "SHA-256"
        key_info = "No key — SHA-256 is a hash function."

    elif method == "hmac":
        token = hmac.new(
            HMAC_KEY, original.encode(), hashlib.sha256
        ).hexdigest()
        label = "HMAC-SHA-256"
        key_info = "Demo shared secret (hex): " + HMAC_KEY.hex()

    else:
        token = base64.b64encode(
            private_key.sign(original.encode())
        ).decode()
        label = "Ed25519 Digital Signature"

        public_bytes = public_key.public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw
        )
        key_info = "Public key (hex): " + public_bytes.hex()

    # RELAY: Automatically tamper with the message.
    if attack == "yes":
        words = original.split()

        if len(words) >= 2:
            words[len(words) // 2] = "HACKED"
            delivered = " ".join(words)
        else:
            delivered = original + " HACKED"
    else:
        delivered = original

    # RECEIVER: Recalculate or verify using the received message.
    received_value = ""
    signature_info = ""

    if method == "hash":
        received_value = hashlib.sha256(
            delivered.encode()
        ).hexdigest()
        verified = hmac.compare_digest(token, received_value)
        value_label = "SHA-256 digest"

    elif method == "hmac":
        received_value = hmac.new(
            HMAC_KEY, delivered.encode(), hashlib.sha256
        ).hexdigest()
        verified = hmac.compare_digest(token, received_value)
        value_label = "HMAC-SHA-256"

    else:
        try:
            public_key.verify(
                base64.b64decode(token), delivered.encode()
            )
            verified = True
        except Exception:
            verified = False

        received_value = "Not applicable — signatures are verified, not recalculated."
        signature_info = "Signature (Base64): " + token
        value_label = "Digital signature"

    status = (
        "PASS — message verified"
        if verified
        else "FAIL — message tampering detected"
    )
    print("\n========== CNS RECEIVER ==========")
    print("Original message :", original)
    print("Received message :", delivered)
    print("Protection       :", label)
    print("Original digest / signature:", token)
    print("Receiver value   :", received_value)
    print("Verification     :", status)
    print("==================================\n")

    # Escape displayed values so they are treated as text.
    original_html = html.escape(original)
    delivered_html = html.escape(delivered)
    token_html = html.escape(token)
    received_html = html.escape(received_value)
    key_html = html.escape(key_info)
    signature_html = html.escape(signature_info)

    result = f"""
    <h3>1. Sender</h3>
    <b>Original message:</b><pre>{original_html}</pre>
    <b>Protection method:</b> {label}<br>
    <b>Original digest / MAC / signature:</b>
    <pre>{token_html}</pre>
    <b>Key information:</b><pre>{key_html}</pre>
    {f"<b>{signature_html}</b>" if signature_info else ""}

    <hr>
    <h3>2. Relay / Attacker</h3>
    <b>Tampering enabled:</b> {attack == "yes"}<br>
    <b>Message delivered:</b><pre>{delivered_html}</pre>

    <hr>
    <h3>3. Receiver</h3>
    <b>Recalculated {value_label}:</b>
    <pre>{received_html}</pre>
    <b>Verification result:</b>
    <h3>{status}</h3>
    """

    return render_template_string(PAGE, result=result)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=False)

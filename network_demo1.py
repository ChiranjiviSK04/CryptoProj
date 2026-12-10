from flask import Flask, request, render_template_string
import hashlib, hmac, base64, html
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization

app = Flask(__name__)
HMAC_KEY = b"cns-classroom-demo-secret"
private_key = Ed25519PrivateKey.generate()
public_key = private_key.public_key()

PAGE = """
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CNS Message Tampering</title>
<style>
body{font-family:Arial;max-width:650px;margin:25px auto;padding:15px;background:#f4f6f8}
h2{color:#183153}textarea,select,button{box-sizing:border-box;width:100%;padding:12px;margin:8px 0;font-size:16px}
button{background:#183153;color:white;border:0;border-radius:6px}
.card{background:white;padding:15px;border-radius:8px;margin-top:15px;overflow-wrap:anywhere}
</style>
<h2>CNS: Message Tampering</h2>
<p>Send a message from this device to the Mac server.</p>
<form method="POST" action="/send">
<label>Message</label><textarea name="message" required>{{ message }}</textarea>
<label>Protection method</label>
<select name="method">
<option value="hash" {% if method == 'hash' %}selected{% endif %}>SHA-256 digest</option>
<option value="hmac" {% if method == 'hmac' %}selected{% endif %}>HMAC-SHA-256</option>
<option value="signature" {% if method == 'signature' %}selected{% endif %}>Ed25519 digital signature</option>
</select>
<label>Network experiment</label>
<select name="attack">
<option value="no" {% if attack == 'no' %}selected{% endif %}>No tampering</option>
<option value="yes" {% if attack == 'yes' %}selected{% endif %}>Tamper with message in relay</option>
</select>
<button>Send Message</button></form>
{% if result %}<div class="card"><h3>Experiment Results</h3>{{result|safe}}</div>{% endif %}
"""

@app.route("/", methods=["GET"])
def home():
    return render_template_string(PAGE, result="", method="hash", attack="no", message="Meet me at 5 PM")

@app.route("/send", methods=["POST"])
def send():
    original = request.form.get("message", "")
    method = request.form.get("method", "hash")
    attack = request.form.get("attack", "no")
    data = original.encode()

    if method == "hash":
        token = hashlib.sha256(data).hexdigest()
        label, key = "SHA-256", "No key — hash function"
    elif method == "hmac":
        token = hmac.new(HMAC_KEY, data, hashlib.sha256).hexdigest()
        label, key = "HMAC-SHA-256", "Demo shared secret (hex): " + HMAC_KEY.hex()
    else:
        token = base64.b64encode(private_key.sign(data)).decode()
        label = "Ed25519 Digital Signature"
        key = "Public key (hex): " + public_key.public_bytes(
            serialization.Encoding.Raw, serialization.PublicFormat.Raw
        ).hex()

    # Simulated relay attack
    words = original.split()
    if attack == "yes":
        if len(words) >= 2:
            words[len(words)//2] = "HACKED"
            delivered = " ".join(words)
        else:
            delivered = original + " HACKED"
    else:
        delivered = original

    received = delivered.encode()
    signature = ""

    if method == "hash":
        value = hashlib.sha256(received).hexdigest()
        verified = hmac.compare_digest(token, value)
    elif method == "hmac":
        value = hmac.new(HMAC_KEY, received, hashlib.sha256).hexdigest()
        verified = hmac.compare_digest(token, value)
    else:
        try:
            public_key.verify(base64.b64decode(token), received)
            verified = True
        except Exception:
            verified = False
        value = "Signature verified, not recalculated"
        signature = "Signature (Base64): " + token

    status = "PASS — message verified" if verified else "FAIL — message tampering detected"

    print("\n========== CNS RECEIVER ==========")
    print("Original message :", original)
    print("Received message :", delivered)
    print("Protection       :", label)
    print("Original digest / signature:", token)
    print("Receiver value   :", value)
    print("Verification     :", status)
    print("==================================\n")

    esc = lambda x: html.escape(str(x))
    result = f"""
    <h3>1. Sender</h3>
    <b>Original message:</b><pre>{esc(original)}</pre>
    <b>Protection method:</b> {label}<br>
    <b>Original digest / MAC / signature:</b><pre>{esc(token)}</pre>
    <b>Key information:</b><pre>{esc(key)}</pre>
    {f"<b>{esc(signature)}</b>" if signature else ""}
    <hr><h3>2. Relay / Attacker</h3>
    <b>Tampering enabled:</b> {attack == "yes"}<br>
    <b>Message delivered:</b><pre>{esc(delivered)}</pre>
    <hr><h3>3. Receiver</h3>
    <b>Received digest / verification data:</b><pre>{esc(value)}</pre>
    <b>Verification result:</b><h3>{status}</h3>
    """
    return render_template_string(PAGE, result=result, method=method, attack=attack, message=original)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002, debug=False)

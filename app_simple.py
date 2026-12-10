import hashlib
import hmac
import secrets
import streamlit as st
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa

st.set_page_config(page_title="SecureComm", page_icon="🛡️", layout="wide")
st.title("🛡️ SecureComm")
st.caption("Message Tampering • SHA-256 • HMAC • RSA Digital Signature")

# Cryptographic helpers
def sha256(message):
    return hashlib.sha256(message.encode()).hexdigest()


def make_hmac(message, key):
    return hmac.new(key, message.encode(), hashlib.sha256).hexdigest()


def sign(message, private_key):
    return private_key.sign(
        message.encode(),
        padding.PSS(mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH),
        hashes.SHA256(),
    )


def verify(message, signature, public_key):
    try:
        public_key.verify(
            signature, message.encode(),
            padding.PSS(mgf=padding.MGF1(hashes.SHA256()),
                        salt_length=padding.PSS.MAX_LENGTH),
            hashes.SHA256(),
        )
        return True
    except InvalidSignature:
        return False


# Keep demo keys and messages during Streamlit reruns
if "secret" not in st.session_state:
    st.session_state.secret = secrets.token_bytes(32)
if "private" not in st.session_state:
    st.session_state.private = rsa.generate_private_key(
        public_exponent=65537, key_size=2048
    )
if "original" not in st.session_state:
    st.session_state.original = "Transfer Rs. 1000 to Bob"
if "received" not in st.session_state:
    st.session_state.received = "Transfer Rs. 9000 to Mallory"

with st.sidebar:
    st.header("Navigation")
    page = st.radio("Choose module", [
        "Dashboard", "Attack Simulator", "SHA-256 Hash",
        "HMAC Authentication", "RSA Digital Signature", "Compare Defenses"
    ])
    if st.button("Reset messages"):
        st.session_state.original = "Transfer Rs. 1000 to Bob"
        st.session_state.received = "Transfer Rs. 9000 to Mallory"
        st.rerun()

st.subheader("Messages")
a, b = st.columns(2)
with a:
    st.text_area("Alice's original message", key="original", height=100)
with b:
    st.text_area("Message received by Bob", key="received", height=100)

original = st.session_state.original
received = st.session_state.received
secret = st.session_state.secret
private = st.session_state.private
public = private.public_key()
changed = original != received

if page == "Dashboard":
    st.subheader("Security dashboard")
    signature = sign(original, private) if original else b""
    checks = [
        ("Message", "MODIFIED" if changed else "UNCHANGED"),
        ("SHA-256", "MATCH" if hmac.compare_digest(sha256(original), sha256(received)) else "MISMATCH"),
        ("HMAC", "VALID" if hmac.compare_digest(make_hmac(original, secret), make_hmac(received, secret)) else "INVALID"),
        ("RSA signature", "VALID" if original and verify(received, signature, public) else "INVALID"),
    ]
    cols = st.columns(4)
    for col, (name, result) in zip(cols, checks):
        col.metric(name, result)
    if changed:
        st.error("Tampering detected: the messages are different.")
    else:
        st.success("The original and received messages match.")

elif page == "Attack Simulator":
    st.subheader("Message tampering simulation")
    st.write("Alice sends a message, an attacker changes it, and Bob receives the modified text.")
    st.write("**Alice:**", original or "(empty message)")
    st.write("**Bob receives:**", received or "(empty message)")
    if st.button("Analyze attack"):
        st.error("Message was modified!") if changed else st.success("No modification detected.")

elif page == "SHA-256 Hash":
    st.subheader("SHA-256 integrity check")
    x, y = st.columns(2)
    x.write("Original digest")
    x.code(sha256(original))
    y.write("Received digest")
    y.code(sha256(received))
    if st.button("Compare hashes"):
        st.success("Hashes match.") if hmac.compare_digest(sha256(original), sha256(received)) else st.error("Hashes differ: tampering detected.")
    st.caption("A plain hash does not authenticate who sent the message; the reference digest must be trusted.")

elif page == "HMAC Authentication":
    st.subheader("HMAC-SHA-256 authentication")
    x, y = st.columns(2)
    x.write("Original message MAC")
    x.code(make_hmac(original, secret))
    y.write("Received message MAC")
    y.code(make_hmac(received, secret))
    if st.button("Verify HMAC"):
        st.success("HMAC valid.") if hmac.compare_digest(make_hmac(original, secret), make_hmac(received, secret)) else st.error("HMAC invalid: tampering detected.")
    st.caption("The sender and receiver share a secret key. Keep real keys private.")

elif page == "RSA Digital Signature":
    st.subheader("RSA digital signature")
    if original:
        signature = sign(original, private)
        st.write("Alice signs the original message; Bob verifies the received message.")
        st.code(signature.hex())
        if st.button("Verify signature"):
            st.success("Signature valid.") if verify(received, signature, public) else st.error("Signature invalid: message changed or signature is not trusted.")
    else:
        st.warning("Enter an original message first.")
    st.caption("Demo uses RSA-PSS with SHA-256. Bob must trust that the public key belongs to Alice.")

elif page == "Compare Defenses":
    st.subheader("Compare security mechanisms")
    st.table({
        "Mechanism": ["SHA-256", "HMAC-SHA-256", "RSA digital signature"],
        "Key needed": ["No", "Shared secret", "Private/public key pair"],
        "Purpose": ["Detect differences with trusted digest", "Integrity and shared-key authentication", "Integrity and signer verification"],
    })

st.divider()
st.caption("Educational local simulation only. No real messages or networks are intercepted.")

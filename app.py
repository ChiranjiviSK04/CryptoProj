
import hashlib
import hmac
import secrets
import streamlit as st
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import rsa, padding

st.set_page_config(
    page_title="SecureComm | Security Lab",
    page_icon="🛡️",
    layout="wide",
)

# ---------------------- ADVANCED DARK UI ----------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

.stApp {
    background:
      radial-gradient(ellipse at 10% 0%, #172c50 0%, transparent 35%),
      linear-gradient(140deg, #070b14, #0c1729 60%, #101426);
    color: #edf4ff;
    font-family: Inter, sans-serif;
}
.block-container {max-width: 1250px; padding-top: 2rem;}
h1,h2,h3 {color:#f2f6ff; letter-spacing:-.03em;}
[data-testid="stSidebar"] {
    background:#080e1a;
    border-right:1px solid #243650;
}
[data-testid="stMetric"] {
    background:linear-gradient(145deg,#172840,#101b2d);
    border:1px solid #2c4564;
    padding:17px;
    border-radius:15px;
}
[data-testid="stMetricLabel"] {color:#9fb3d0;}
[data-testid="stMetricValue"] {color:#f4f8ff;}
.stButton>button {
    background:linear-gradient(110deg,#3478f6,#4c91ff);
    color:white;
    border:1px solid #548eff;
    border-radius:10px;
    min-height:44px;
    font-weight:700;
}
.stButton>button:hover {color:white; border-color:#a6c6ff;}
.stTextArea textarea {
    background:#0a1423 !important;
    color:#eef5ff !important;
    border:1px solid #304866 !important;
    border-radius:10px !important;
}
.sc-hero {
    padding:30px;
    border:1px solid #2d4567;
    border-radius:22px;
    background:linear-gradient(120deg,#172b49,#0b1729);
    margin-bottom:22px;
}
.sc-tag {
    color:#7fc2ff;
    font-size:12px;
    font-weight:800;
    letter-spacing:3px;
}
.sc-title {
    color:#f4f8ff;
    font-size:42px;
    font-weight:800;
    margin:8px 0;
}
.sc-sub {color:#a9bad3;font-size:15px;}
.sc-card {
    background:linear-gradient(145deg,#15253b,#0e192b);
    border:1px solid #2a405d;
    border-radius:15px;
    padding:20px;
    min-height:115px;
}
.sc-label {
    color:#88a9d2;
    font-size:11px;
    font-weight:800;
    letter-spacing:1.5px;
    margin-bottom:10px;
}
.sc-value {color:#edf5ff;font-size:19px;font-weight:700;}
.sc-muted {color:#9db0ca;font-size:13px;}
hr {border-color:#263953;}
</style>
""", unsafe_allow_html=True)


# ---------------------- CRYPTOGRAPHIC FUNCTIONS ----------------------
def sha256(message):
    return hashlib.sha256(message.encode("utf-8")).hexdigest()


def make_hmac(message, key):
    return hmac.new(
        key, message.encode("utf-8"), hashlib.sha256
    ).hexdigest()


def sign_message(message, private_key):
    return private_key.sign(
        message.encode("utf-8"),
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH,
        ),
        hashes.SHA256(),
    )


def verify_signature(message, signature, public_key):
    try:
        public_key.verify(
            signature,
            message.encode("utf-8"),
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH,
            ),
            hashes.SHA256(),
        )
        return True
    except InvalidSignature:
        return False


# ---------------------- SESSION KEYS ----------------------
if "secret_key" not in st.session_state:
    st.session_state.secret_key = secrets.token_bytes(32)

if "rsa_key" not in st.session_state:
    st.session_state.rsa_key = rsa.generate_private_key(
        public_exponent=65537, key_size=2048
    )

if "original" not in st.session_state:
    st.session_state.original = "Transfer Rs. 1000 to Bob"

if "received" not in st.session_state:
    st.session_state.received = "Transfer Rs. 9000 to Mallory"


# ---------------------- SIDEBAR ----------------------
with st.sidebar:
    st.markdown("## 🛡️ SecureComm")
    st.caption("CRYPTOGRAPHY • SECURITY LAB")
    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Dashboard",
            "Attack Simulator",
            "SHA-256 Hash",
            "HMAC Authentication",
            "RSA Digital Signature",
            "Compare Defenses",
        ],
    )

    st.divider()
   

    if st.button("↻ Reset messages", use_container_width=True):
        st.session_state.original = "Transfer Rs. 1000 to Bob"
        st.session_state.received = "Transfer Rs. 9000 to Mallory"
        st.rerun()


# ---------------------- HEADER ----------------------
st.markdown("""
<div class="sc-hero">
  <div class="sc-tag">CYBERSECURITY / MESSAGE INTEGRITY</div>
  <div class="sc-title">🛡️ SecureComm</div>
  <div class="sc-sub">
    Message Tampering Simulator — explore attacks, verify integrity,
    and authenticate messages with cryptography.
  </div>
</div>
""", unsafe_allow_html=True)

a, b, c = st.columns(3)
with a:
    st.markdown("""
    <div class="sc-card">
    <div class="sc-label">01 / ATTACK</div>
    <div class="sc-value">Message Tampering</div>
    <div class="sc-muted">Simulate unauthorized changes</div>
    </div>""", unsafe_allow_html=True)
with b:
    st.markdown("""
    <div class="sc-card">
    <div class="sc-label">02 / INTEGRITY</div>
    <div class="sc-value">SHA-256 + HMAC</div>
    <div class="sc-muted">Detect and authenticate changes</div>
    </div>""", unsafe_allow_html=True)
with c:
    st.markdown("""
    <div class="sc-card">
    <div class="sc-label">03 / AUTHENTICITY</div>
    <div class="sc-value">RSA Signature</div>
    <div class="sc-muted">Verify with a public key</div>
    </div>""", unsafe_allow_html=True)

st.write("")

# Shared inputs for every module
with st.expander("✉️ Configure messages", expanded=True):
    left, right = st.columns(2)
    with left:
        st.text_area(
            "🟦 Alice's original message",
            key="original",
            height=100,
        )
    with right:
        st.text_area(
            "🟥 Message received by Bob",
            key="received",
            height=100,
        )

original = st.session_state.original
received = st.session_state.received
changed = original != received
secret_key = st.session_state.secret_key
private_key = st.session_state.rsa_key
public_key = private_key.public_key()


# ---------------------- DASHBOARD ----------------------

# ---------------------- ADVANCED LIVE DASHBOARD ----------------------
if page == "Dashboard":
    st.markdown("### Security Operations Center")
    st.caption(
        "LIVE ANALYSIS / MESSAGE INTEGRITY / CRYPTOGRAPHIC VERIFICATION"
    )

    # Calculate actual verification states from current inputs.
    original_hash = sha256(original)
    received_hash = sha256(received)
    hash_ok = hmac.compare_digest(original_hash, received_hash)

    original_mac = make_hmac(original, secret_key)
    received_mac = make_hmac(received, secret_key)
    hmac_ok = hmac.compare_digest(original_mac, received_mac)

    if original:
        dashboard_signature = sign_message(original, private_key)
        signature_ok = verify_signature(
            received, dashboard_signature, public_key
        )
    else:
        signature_ok = False

    threat_label = "MODIFIED" if changed else "UNCHANGED"
    threat_color = "#FB7185" if changed else "#6EE7B7"

    def status_card(icon, label, value, color, detail):
        st.markdown(
            f"""
            <div class="sc-card" style="min-height:145px;">
              <div style="display:flex;justify-content:space-between;
                          align-items:center;">
                <span class="sc-label">{label}</span>
                <span style="font-size:21px;">{icon}</span>
              </div>
              <div style="font-size:24px;font-weight:800;
                          color:{color};margin:8px 0;">
                {value}
              </div>
              <div class="sc-muted">{detail}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    c1, c2, c3, c4 = st.columns(4, gap="medium")

    with c1:
        status_card(
            "◈", "THREAT STATUS", threat_label, threat_color,
            "Message comparison"
        )

    with c2:
        status_card(
            "⌁", "SHA-256",
            "MATCH" if hash_ok else "MISMATCH",
            "#6EE7B7" if hash_ok else "#FB7185",
            "Digest comparison"
        )

    with c3:
        status_card(
            "⌘", "HMAC",
            "VALID" if hmac_ok else "INVALID",
            "#6EE7B7" if hmac_ok else "#FB7185",
            "Shared-key authentication"
        )

    with c4:
        status_card(
            "✳", "RSA SIGNATURE",
            "VALID" if signature_ok else "INVALID",
            "#6EE7B7" if signature_ok else "#FB7185",
            "Public-key verification"
        )

    st.write("")

    # Message flow visualization
    st.markdown("### Message transmission monitor")

    flow1, flow2, flow3 = st.columns([1, 0.25, 1])

    with flow1:
        st.markdown(
            f"""
            <div class="sc-card" style="border-color:#3977bd;">
              <div class="sc-label">NODE 01 / SENDER</div>
              <div class="sc-value" style="color:#93C5FD;">
                🟦 ALICE
              </div>
              <div class="sc-muted">Original message</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with flow2:
        st.markdown(
            "<div style='text-align:center;padding-top:35px;"
            "font-size:26px;color:#6F8DB7;'>→</div>",
            unsafe_allow_html=True,
        )

    with flow3:
        st.markdown(
            f"""
            <div class="sc-card" style="border-color:#397B68;">
              <div class="sc-label">NODE 02 / RECEIVER</div>
              <div class="sc-value" style="color:#6EE7B7;">
                🟩 BOB
              </div>
              <div class="sc-muted">Received message</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.write("")

    # Actual message comparison
    with st.expander("Inspect original and received messages"):
        m1, m2 = st.columns(2)

        with m1:
            st.markdown("**Original message**")
            st.code(original or "(empty message)")

        with m2:
            st.markdown("**Received message**")
            st.code(received or "(empty message)")

    st.markdown("### Verification summary")

    if changed:
        st.error(
            "MESSAGE MODIFIED — the received content differs from "
            "the original. Review the cryptographic checks below."
        )
    else:
        st.success(
            "MESSAGES MATCH — the original and received text are identical."
        )

    r1, r2 = st.columns(2)

    with r1:
        st.markdown("**SHA-256 digest check**")
        if hash_ok:
            st.success("The two calculated digests match.")
        else:
            st.error("The calculated digests differ.")

    with r2:
        st.markdown("**HMAC authentication check**")
        if hmac_ok:
            st.success("The HMAC values match.")
        else:
            st.error("The HMAC values differ.")

    



# ---------------------- ATTACK SIMULATOR ----------------------
elif page == "Attack Simulator":
    st.markdown("### ⚡ Message Tampering Attack Simulator")
    st.write(
        "Change the received message above and run the simulation. "
        "This models an attacker modifying content; it does not access "
        "real messages or networks."
    )

    x, y = st.columns(2)
    with x:
        st.markdown("#### 🟦 Original")
        st.code(original or "(empty message)")
    with y:
        st.markdown("#### 🟥 Received")
        st.code(received or "(empty message)")

    if st.button("⚡ Analyze attack", use_container_width=True):
        if changed:
            st.error("ATTACK SUCCESSFUL — the message contents differ.")
        else:
            st.success("No content modification detected in these inputs.")


# ---------------------- SHA-256 ----------------------
elif page == "SHA-256 Hash":
    st.markdown("### 🔎 SHA-256 Hash Verification")
    st.write(
        "SHA-256 creates a 256-bit digest, displayed as 64 hexadecimal "
        "characters. A message change produces a different digest."
    )

    original_hash = sha256(original)
    received_hash = sha256(received)

    x, y = st.columns(2)
    with x:
        st.markdown("#### Original digest")
        st.code(original_hash)
    with y:
        st.markdown("#### Received digest")
        st.code(received_hash)

    if st.button("🔐 Compare hashes", use_container_width=True):
        if hmac.compare_digest(original_hash, received_hash):
            st.success("INTEGRITY CHECK PASSED — hashes match.")
        else:
            st.error("TAMPERING DETECTED — hashes differ.")

    st.caption(
        "The original digest is treated as trusted in this demo. A plain "
        "hash alone does not authenticate the sender."
    )


# ---------------------- HMAC ----------------------
elif page == "HMAC Authentication":
    st.markdown("### 🔑 HMAC-SHA-256 Authentication")
    st.write(
        "Alice and Bob share a secret key. Bob checks the received message "
        "against the MAC generated for Alice's original message."
    )

    original_mac = make_hmac(original, secret_key)
    received_mac = make_hmac(received, secret_key)

    with st.expander("Show demo shared key"):
        st.code(secret_key.hex())
        st.caption("Demo only: production keys must be protected.")

    x, y = st.columns(2)
    with x:
        st.markdown("#### Original message MAC")
        st.code(original_mac)
    with y:
        st.markdown("#### Received message MAC")
        st.code(received_mac)

    if st.button("🛡️ Verify HMAC", use_container_width=True):
        if hmac.compare_digest(original_mac, received_mac):
            st.success("HMAC VALID — message integrity verified.")
        else:
            st.error("HMAC INVALID — tampering detected.")

    st.caption(
        "The original MAC is retained locally for this demonstration. "
        "In a real protocol, Bob verifies the MAC received from Alice. "
        "An attacker without the secret key cannot ordinarily forge it."
    )


# ---------------------- RSA DIGITAL SIGNATURE ----------------------
elif page == "RSA Digital Signature":
    st.markdown("### ✍️ RSA Digital Signature")
    st.write(
        "Alice signs the original message using her private key. Bob "
        "verifies that signature using Alice's public key."
    )

    x, y = st.columns(2)
    with x:
        st.markdown("""
        <div class="sc-card">
        <div class="sc-label">🔐 PRIVATE KEY</div>
        <div class="sc-value">Alice signs</div>
        <div class="sc-muted">Never share the private key.</div>
        </div>""", unsafe_allow_html=True)
    with y:
        st.markdown("""
        <div class="sc-card">
        <div class="sc-label">🔓 PUBLIC KEY</div>
        <div class="sc-value">Bob verifies</div>
        <div class="sc-muted">Must be trusted as Alice's key.</div>
        </div>""", unsafe_allow_html=True)

    if not original:
        st.warning("Enter an original message first.")
    else:
        signature = sign_message(original, private_key)
        st.markdown("#### Digital signature")
        st.code(signature.hex())

        if st.button("✍️ Verify signature", use_container_width=True):
            if verify_signature(original, signature, public_key):
                st.success("Original message: signature valid.")
            else:
                st.error("Original message: signature invalid.")

            if verify_signature(received, signature, public_key):
                st.success("Received message: signature valid.")
            else:
                st.error("Received message: INVALID — tampering detected.")

    st.caption(
        "Uses RSA-PSS with SHA-256. Bob must trust that the public key "
        "really belongs to Alice."
    )


# ---------------------- COMPARISON ----------------------
elif page == "Compare Defenses":
    st.markdown("### 🧭 Compare the defenses")

    st.table({
        "Mechanism": [
            "SHA-256",
            "HMAC-SHA-256",
            "RSA Digital Signature",
        ],
        "Key required": [
            "No",
            "Shared secret",
            "Private signing key",
        ],
        "Verification": [
            "Trusted digest",
            "Shared secret",
            "Trusted public key",
        ],
        "Detects changes": [
            "Yes, with trusted digest",
            "Yes",
            "Yes",
        ],
        "Authentication": [
            "No, not by itself",
            "Shared-key holder",
            "Signing key, if identity is trusted",
        ],
    }, hide_index=True)

    st.success(
        "A hash detects differences against a trusted reference. HMAC adds "
        "shared-key authentication. Digital signatures enable public-key "
        "verification of a message's integrity and signer."
    )


# ---------------------- FOOTER ----------------------

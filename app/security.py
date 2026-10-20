import hashlib
import hmac
from cryptography.fernet import Fernet

SECRET_KEY = Fernet.generate_key()
cipher = Fernet(SECRET_KEY)
HMAC_SECRET = b"rbih_hackathon_secure_signature_2026"

def hash_vpa(vpa: str) -> str:
    """SHA-256 Pseudonymization for VPAs/Phone Numbers."""
    return hashlib.sha256(vpa.encode()).hexdigest()[:16]

def encrypt_sensitive_data(data: str) -> str:
    """AES-256 Field-Level Encryption."""
    return cipher.encrypt(data.encode()).decode()

def verify_hmac_signature(payload_str: str, signature: str) -> bool:
    """Validates request integrity."""
    expected_sig = hmac.new(HMAC_SECRET, payload_str.encode(), hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected_sig, signature)
import re
import base64
from cryptography.fernet import Fernet
from app.config import settings

def _get_fernet() -> Fernet:
    key_str = settings.VISION_SECRET_KEY
    try:
        # Validate or pad to 32 bytes URL-safe base64
        key_bytes = key_str.encode("utf-8")
        if len(key_bytes) != 44:
            # Hash or pad to generate 32 bytes base64
            padded = base64.urlsafe_b64encode(key_bytes[:32].ljust(32, b"0"))
            return Fernet(padded)
        return Fernet(key_bytes)
    except Exception:
        # Fallback to deterministic safe 32-byte key
        safe_key = base64.urlsafe_b64encode(b"vision_super_secure_key_32bytes!")
        return Fernet(safe_key)

def encrypt_key(plain_key: str) -> str:
    """Encrypts an API key for secure backend storage."""
    if not plain_key:
        return ""
    f = _get_fernet()
    encrypted = f.encrypt(plain_key.encode("utf-8"))
    return encrypted.decode("utf-8")

def decrypt_key(encrypted_key: str) -> str:
    """Decrypts a stored API key for outgoing API requests."""
    if not encrypted_key:
        return ""
    try:
        f = _get_fernet()
        decrypted = f.decrypt(encrypted_key.encode("utf-8"))
        return decrypted.decode("utf-8")
    except Exception as e:
        return ""

def mask_key(key: str) -> str:
    """Masks an API key for safe UI presentation (e.g. sk-...9f3a)."""
    if not key:
        return ""
    clean = key.strip()
    if len(clean) <= 8:
        return "••••••••"
    prefix = clean[:4]
    suffix = clean[-4:]
    return f"{prefix}...{suffix}"

# Regex patterns for common API keys to redact from logs/traces
SENSITIVE_PATTERNS = [
    re.compile(r"sk-[a-zA-Z0-9_-]{20,}", re.IGNORECASE),
    re.compile(r"AIza[0-9A-Za-z-_]{35}", re.IGNORECASE),
    re.compile(r"sk-ant-[a-zA-Z0-9_-]{20,}", re.IGNORECASE),
    re.compile(r"(api[_-]?key|secret|password|token)\s*[:=]\s*['\"]?([a-zA-Z0-9_.-]{16,})['\"]?", re.IGNORECASE),
]

def redact_sensitive(text: str) -> str:
    """Redacts API keys and secrets from logs, diffs, and error messages."""
    if not text:
        return ""
    result = text
    for pattern in SENSITIVE_PATTERNS:
        result = pattern.sub(r"[REDACTED_CREDENTIAL]", result)
    return result

import pytest
from app.security.crypto import encrypt_key, decrypt_key, mask_key, redact_sensitive

def test_encryption_and_decryption():
    raw_key = "sk-proj-test1234567890abcdefghijklmn"
    encrypted = encrypt_key(raw_key)
    assert encrypted != raw_key
    assert len(encrypted) > 20
    
    decrypted = decrypt_key(encrypted)
    assert decrypted == raw_key

def test_key_masking():
    raw_key = "sk-1234567890abcdef"
    masked = mask_key(raw_key)
    assert masked == "sk-1...cdef"
    assert "234567890ab" not in masked
    
    # Short keys
    assert mask_key("short") == "••••••••"
    assert mask_key("") == ""

def test_log_redaction():
    log_line = "Error communicating with OpenAI using key sk-proj-abcdef12345678901234567890 in request."
    redacted = redact_sensitive(log_line)
    assert "sk-proj-abcdef12345678901234567890" not in redacted
    assert "[REDACTED_CREDENTIAL]" in redacted

"""
Unit tests for mathematical and syntactic validators.
"""

from pii_redactor.validation import (
    validate_aadhaar,
    validate_ifsc,
    validate_ipv4,
    validate_ipv6,
    validate_luhn,
    validate_pan,
)


def test_luhn_validator():
    # Valid credit card numbers (pass Luhn)
    assert validate_luhn("4532-0150-1234-5671") is True
    assert validate_luhn("4532015012345671") is True

    # Invalid numbers (fail Luhn)
    assert validate_luhn("4532015012345679") is False
    assert validate_luhn("1234") is False
    assert validate_luhn("abcdefghijklmno") is False


def test_ip_validator():
    # IPv4
    assert validate_ipv4("192.168.1.1") is True
    assert validate_ipv4("8.8.8.8") is True
    assert validate_ipv4("999.999.999.999") is False
    assert validate_ipv4("invalid_ip") is False

    # IPv6
    assert validate_ipv6("2001:0db8:85a3:0000:0000:8a2e:0370:7334") is True
    assert validate_ipv6("::1") is True
    assert validate_ipv6("2001:xyz:85a3") is False


def test_indian_pii_validators():
    # Aadhaar (Verhoeff)
    assert validate_aadhaar("3675 9834 1215") is True
    assert validate_aadhaar("1234 5678 9012") is False

    # PAN
    assert validate_pan("ABCDE1234F") is True
    assert validate_pan("INVALIDPAN") is False

    # IFSC
    assert validate_ifsc("SBIN0001234") is True
    assert validate_ifsc("SBIN1001234") is False

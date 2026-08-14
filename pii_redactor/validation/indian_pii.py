"""
Validation module for Indian PII identifiers including Aadhaar (Verhoeff Checksum),
Permanent Account Number (PAN), and IFSC bank codes.
"""

import re

# Verhoeff algorithm multiplication table
_VERHOEFF_D = [
    [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
    [1, 2, 3, 4, 0, 6, 7, 8, 9, 5],
    [2, 3, 4, 0, 1, 7, 8, 9, 5, 6],
    [3, 4, 0, 1, 2, 8, 9, 5, 6, 7],
    [4, 0, 1, 2, 3, 9, 5, 6, 7, 8],
    [5, 9, 8, 7, 6, 0, 1, 2, 3, 4],
    [6, 5, 9, 8, 7, 1, 2, 3, 4, 0],
    [7, 6, 5, 9, 8, 2, 3, 4, 0, 1],
    [8, 7, 6, 5, 9, 3, 4, 0, 1, 2],
    [9, 8, 7, 6, 5, 4, 0, 1, 2, 3],
]

# Verhoeff algorithm permutation table
_VERHOEFF_P = [
    [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
    [1, 5, 7, 6, 2, 8, 3, 0, 9, 4],
    [5, 8, 0, 3, 7, 9, 6, 1, 4, 2],
    [8, 9, 1, 6, 0, 4, 3, 5, 2, 7],
    [9, 4, 5, 3, 1, 2, 6, 8, 7, 0],
    [4, 2, 8, 6, 5, 7, 3, 9, 0, 1],
    [2, 7, 9, 3, 8, 0, 6, 4, 1, 5],
    [7, 0, 4, 6, 9, 1, 3, 2, 5, 8],
]


def validate_aadhaar(aadhaar_number: str) -> bool:
    """
    Validates a 12-digit Indian Aadhaar number using the Verhoeff checksum algorithm.

    Args:
        aadhaar_number: Raw Aadhaar string (digits, optional spaces or hyphens).

    Returns:
        True if valid Aadhaar according to Verhoeff checksum, False otherwise.
    """
    digits = re.sub(r"\D", "", aadhaar_number)
    
    if len(digits) != 12 or digits.startswith(("0", "1")):
        return False

    checksum = 0
    reversed_digits = [int(d) for d in reversed(digits)]

    for i, digit in enumerate(reversed_digits):
        checksum = _VERHOEFF_D[checksum][_VERHOEFF_P[i % 8][digit]]

    return checksum == 0


def validate_pan(pan_number: str) -> bool:
    """
    Validates Indian Permanent Account Number (PAN) syntax.

    PAN Format: 5 uppercase letters + 4 digits + 1 uppercase letter.

    Args:
        pan_number: Candidate PAN string.

    Returns:
        True if valid PAN format, False otherwise.
    """
    pan = pan_number.strip().upper()
    pattern = r"^[A-Z]{5}[0-9]{4}[A-Z]$"
    return bool(re.match(pattern, pan))


def validate_ifsc(ifsc_code: str) -> bool:
    """
    Validates Indian Financial System Code (IFSC) structure.

    IFSC Format: 4 letters (Bank code) + '0' (Control char) + 6 alphanumeric digits.

    Args:
        ifsc_code: Candidate IFSC string.

    Returns:
        True if valid IFSC format, False otherwise.
    """
    ifsc = ifsc_code.strip().upper()
    pattern = r"^[A-Z]{4}0[A-Z0-9]{6}$"
    return bool(re.match(pattern, ifsc))

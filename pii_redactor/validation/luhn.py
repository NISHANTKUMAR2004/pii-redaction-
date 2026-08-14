"""
Luhn algorithm (Mod 10) validator for credit card number candidate verification.
"""

import re


def validate_luhn(card_number: str) -> bool:
    """
    Validates a credit card number using the Luhn Mod 10 formula.

    Args:
        card_number: Raw credit card string (can contain spaces or dashes).

    Returns:
        True if valid card number according to Luhn algorithm, False otherwise.
    """
    # Strip non-digits
    digits = re.sub(r"\D", "", card_number)
    
    if not digits or len(digits) < 13 or len(digits) > 19:
        return False

    checksum = 0
    reverse_digits = digits[::-1]

    for index, char in enumerate(reverse_digits):
        n = int(char)
        if index % 2 == 1:
            n = n * 2
            if n > 9:
                n -= 9
        checksum += n

    return checksum % 10 == 0

"""
IP address validator using standard library ipaddress module.
"""

import ipaddress


def validate_ipv4(ip_str: str) -> bool:
    """
    Validates if a string is a valid IPv4 address.

    Args:
        ip_str: Candidate IP string.

    Returns:
        True if valid IPv4 address, False otherwise.
    """
    try:
        ip = ipaddress.IPv4Address(ip_str.strip())
        return True
    except ValueError:
        return False


def validate_ipv6(ip_str: str) -> bool:
    """
    Validates if a string is a valid IPv6 address.

    Args:
        ip_str: Candidate IP string.

    Returns:
        True if valid IPv6 address, False otherwise.
    """
    try:
        ip = ipaddress.IPv6Address(ip_str.strip())
        return True
    except ValueError:
        return False

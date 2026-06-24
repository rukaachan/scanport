RISK_LABELS = {
    21: ("Plaintext file transfer", "Use SFTP/FTPS and restrict access"),
    22: ("Remote admin", "Use keys, MFA, and IP allowlists"),
    23: ("High risk plaintext", "Disable Telnet; use SSH instead"),
    80: ("Web service", "Review HTTPS and access controls"),
    443: ("Web service", "Keep TLS and web software updated"),
    3306: ("Database exposed", "Restrict DB to private network"),
    3389: ("Remote desktop", "Restrict RDP and use VPN/MFA"),
    5432: ("Database exposed", "Restrict DB to private network"),
}


def risk_label(port: int) -> tuple[str, str]:
    return RISK_LABELS.get(port, ("Normal", "Review if service should be exposed"))

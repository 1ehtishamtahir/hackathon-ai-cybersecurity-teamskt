"""
score_calculator.py — Utility module for calculating the numerical security risk score.

Calculates a standardized security score based on findings from the scanning agents
and assigns a risk category rating.
"""

def calculate_security_score(
    vulnerability_result: dict,
    password_result: dict,
    phishing_result: dict,
    breach_result: dict,
    system_info: dict = None
) -> dict:
    """
    Computes a numerical security score starting from 100 based on specific assessment metrics.

    Rule List:
    - Start at 100
    - Critical vulnerability: -15 each (from vulnerability_result critical_count)
    - High vulnerability: -10 each (from vulnerability_result high_count)
    - Public WiFi detected: -15 (if 'public' or 'guest' is in network_type)
    - No password policy: -10 (if password_result has_password_policy is False)
    - High phishing risk: -10 (if phishing_result phishing_risk_level is 'high')
    - Payment data unencrypted: -15 (if 'card' or 'payment' or 'credit' in data_stored and 'unencrypted' in data_stored)
    - No backup system: -8 (if backup system is explicitly absent in system_info, default check 'backup' not in software/system_info)
    - No incident plan: -5 (if incident plan is absent / not mentioned)
    - Outdated software: -7 each (from vulnerability_result outdated_software_count or inferred)
    - SSL certificate valid: +5 (if explicitly confirmed, else 0)
    - 2FA enabled: +5 (if password_result two_factor_enabled is True)
    - Regular backups confirmed: +5 (if backup confirmed, e.g. 'backup' in software/system_info and not explicitly absent)

    :return: dict with score, rating, and point breakdown
    """
    score = 100
    breakdown = []
    
    # 1. System info extraction helpers
    sys_info = system_info if system_info else {}
    network_type = str(sys_info.get("network_type", "")).lower()
    data_stored = str(sys_info.get("data_stored", "")).lower()
    software_used = str(sys_info.get("software_used", "")).lower()
    system_type = str(sys_info.get("system_type", "")).lower()
    
    # 2. Critical & High vulnerabilities
    crit_count = vulnerability_result.get("critical_count", 0)
    if crit_count > 0:
        penalty = crit_count * 15
        score -= penalty
        breakdown.append({"reason": f"Critical vulnerability exposure (x{crit_count})", "points": -penalty})

    high_count = vulnerability_result.get("high_count", 0)
    if high_count > 0:
        penalty = high_count * 10
        score -= penalty
        breakdown.append({"reason": f"High vulnerability exposure (x{high_count})", "points": -penalty})

    # 3. Public WiFi
    if "public" in network_type or "guest" in network_type or "open" in network_type:
        score -= 15
        breakdown.append({"reason": "Public, guest, or open Wi-Fi network detected", "points": -15})

    # 4. Password Policy
    if not password_result.get("has_password_policy", False):
        score -= 10
        breakdown.append({"reason": "No password complexity policy enforced", "points": -10})

    # 5. High Phishing Risk
    if phishing_result.get("phishing_risk_level", "").lower() == "high":
        score -= 10
        breakdown.append({"reason": "High susceptibility to phishing attacks", "points": -10})

    # 6. Unencrypted Payment Data
    if ("card" in data_stored or "payment" in data_stored or "credit" in data_stored) and ("unencrypted" in data_stored or "plain" in data_stored):
        score -= 15
        breakdown.append({"reason": "Sensitive payment card details stored without encryption", "points": -15})

    # 7. Backup Checks
    has_backup = ("backup" in software_used or "backup" in system_type or "backup" in network_type or "backups" in data_stored)
    has_no_backup = ("no backup" in software_used or "no backup" in data_stored or "without backup" in system_type)
    
    if has_no_backup or not has_backup:
        score -= 8
        breakdown.append({"reason": "No regular backup system identified", "points": -8})
    else:
        score += 5
        breakdown.append({"reason": "Regular backups confirmed", "points": 5})

    # 8. No Incident Plan
    # Since we are creating one now, we default to assume the client doesn't have a plan yet
    has_incident_plan = "incident plan" in software_used or "response plan" in system_type
    if not has_incident_plan:
        score -= 5
        breakdown.append({"reason": "No prior documented incident response plan", "points": -5})

    # 9. Outdated Software
    outdated_count = vulnerability_result.get("outdated_software_count", 0)
    if outdated_count > 0:
        penalty = outdated_count * 7
        score -= penalty
        breakdown.append({"reason": f"Outdated software application versions (x{outdated_count})", "points": -penalty})

    # 10. SSL Certificate Valid
    if "https" in system_type or "ssl" in software_used or "ssl" in system_type or "valid certificate" in system_type:
        score += 5
        breakdown.append({"reason": "Valid SSL/TLS certificate configuration", "points": 5})

    # 11. 2FA Enabled
    if password_result.get("two_factor_enabled", False):
        score += 5
        breakdown.append({"reason": "Multi-factor authentication (MFA/2FA) active", "points": 5})

    # Clamp Score between 0 and 100
    score = max(0, min(100, score))

    # Rating categorization
    if score >= 90:
        rating = "SECURE"
    elif score >= 70:
        rating = "MODERATE RISK"
    elif score >= 50:
        rating = "HIGH RISK"
    else:
        rating = "CRITICAL"

    return {
        "score": score,
        "rating": rating,
        "breakdown": breakdown
    }

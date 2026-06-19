"""
incident_responder.py — Agent responsible for automated incident response.

Executes predefined playbooks when a threat or vulnerability is confirmed.
"""


class IncidentResponderAgent:
    """
    Lightweight incident responder that runs a predefined containment playbook
    based on the current threat level determined by the pipeline.
    """

    PLAYBOOKS = {
        "CRITICAL": [
            "Isolate affected systems from the network immediately.",
            "Revoke all active user sessions and API tokens.",
            "Notify the security team and executive leadership.",
            "Begin forensic evidence collection (logs, memory dumps).",
            "Engage external incident response firm if needed.",
            "Prepare breach disclosure notification per applicable regulations.",
        ],
        "HIGH": [
            "Block suspicious IP addresses and disable compromised accounts.",
            "Force password resets for all users in affected departments.",
            "Enable enhanced logging and monitoring on affected services.",
            "Conduct emergency security briefing with IT team.",
            "Review and patch identified vulnerabilities within 24 hours.",
        ],
        "MODERATE": [
            "Review firewall and access control rules.",
            "Enable multi-factor authentication on all critical accounts.",
            "Schedule vulnerability patching within 72 hours.",
            "Increase frequency of security log reviews.",
        ],
        "LOW": [
            "Document findings for the next security review cycle.",
            "Update security awareness training materials.",
            "Schedule routine penetration test.",
        ],
    }

    def respond(self, threat_level: str) -> dict:
        """
        Returns the incident response playbook for the given threat level.

        :param threat_level: One of CRITICAL, HIGH, MODERATE, LOW
        :return: dict with playbook steps
        """
        level = threat_level.upper()
        steps = self.PLAYBOOKS.get(level, self.PLAYBOOKS["LOW"])
        return {
            "threat_level": level,
            "playbook_steps": steps,
            "summary": f"Incident response playbook activated for {level} threat level. "
                       f"{len(steps)} containment actions queued."
        }


def run_incident_response(threat_level: str) -> dict:
    """Convenience function wrapping IncidentResponderAgent."""
    agent = IncidentResponderAgent()
    return agent.respond(threat_level)

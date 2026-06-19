"""
threat_detector.py — Agent responsible for real-time threat detection.

Analyzes vulnerability and breach data to classify the current threat level
and provide actionable threat intelligence summaries.
"""

import os
import json
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")


class ThreatDetectorAgent:
    """
    Synthesizes pipeline findings to determine the real-time threat posture
    of the organization and provide targeted threat intelligence.
    """

    THREAT_THRESHOLDS = {
        "CRITICAL": lambda v, b: v.get("critical_count", 0) >= 3 or b.get("breach_count", 0) >= 5,
        "HIGH": lambda v, b: v.get("critical_count", 0) >= 1 or v.get("high_count", 0) >= 3 or b.get("breach_count", 0) >= 2,
        "MODERATE": lambda v, b: v.get("high_count", 0) >= 1 or b.get("breach_count", 0) >= 1,
    }

    def detect(self, vulnerability_results: dict, breach_results: dict) -> dict:
        """
        Classifies the current threat level based on vulnerability and breach data.

        :param vulnerability_results: Output from vulnerability_scanner agent
        :param breach_results: Output from breach_checker agent
        :return: dict with threat_level, indicators, and recommendations
        """
        threat_level = "LOW"
        for level, condition in self.THREAT_THRESHOLDS.items():
            if condition(vulnerability_results, breach_results):
                threat_level = level
                break

        indicators = []
        crit = vulnerability_results.get("critical_count", 0)
        high = vulnerability_results.get("high_count", 0)
        breaches = breach_results.get("breach_count", 0)

        if crit > 0:
            indicators.append(f"{crit} critical severity vulnerabilities detected in system configuration.")
        if high > 0:
            indicators.append(f"{high} high severity vulnerabilities require patching.")
        if breaches > 0:
            breach_names = breach_results.get("breach_names", [])
            indicators.append(f"Email found in {breaches} data breach(es): {', '.join(breach_names)}.")
        if not indicators:
            indicators.append("No immediate critical threats detected in current scan.")

        recommendations = {
            "CRITICAL": "Initiate emergency incident response protocol immediately.",
            "HIGH": "Prioritize patching within 24 hours and audit all privileged accounts.",
            "MODERATE": "Schedule patching within 72 hours and review access controls.",
            "LOW": "Continue routine security monitoring and schedule next assessment."
        }

        return {
            "threat_level": threat_level,
            "threat_indicators": indicators,
            "recommended_action": recommendations[threat_level],
            "summary": (
                f"Threat assessment complete. Current posture classified as {threat_level}. "
                f"{len(indicators)} active indicator(s) identified."
            )
        }


def detect_threats(vulnerability_results: dict, breach_results: dict) -> dict:
    """Convenience function wrapping ThreatDetectorAgent."""
    agent = ThreatDetectorAgent()
    return agent.detect(vulnerability_results, breach_results)

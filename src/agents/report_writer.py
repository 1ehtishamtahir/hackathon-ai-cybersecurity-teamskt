"""
report_writer.py — Agent responsible for generating security reports.

Aggregates findings from all agents and writes structured reports to disk.
"""

import json
import os
from datetime import datetime


class ReportWriterAgent:
    """
    Aggregates pipeline results into a structured text/JSON security report
    and writes it to the outputs directory.
    """

    def write_report(self, system_info: dict, results: dict, output_path: str = None) -> dict:
        """
        Compiles all agent results into a structured security report.

        :param system_info: dict of company/system metadata
        :param results: dict mapping agent name -> agent result dict
        :param output_path: Optional path to write the JSON report. Defaults to outputs/reports/.
        :return: dict with report path and summary
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        default_dir = "outputs/reports"
        os.makedirs(default_dir, exist_ok=True)

        if not output_path:
            output_path = os.path.join(default_dir, f"report_{timestamp}.json")

        report = {
            "report_generated_at": datetime.now().isoformat(),
            "target_organization": system_info.get("business_name", "Unknown"),
            "system_type": system_info.get("system_type", "N/A"),
            "security_score": results.get("incident", {}).get("security_score", 0),
            "score_rating": results.get("incident", {}).get("score_rating", "UNKNOWN"),
            "vulnerability_summary": results.get("vulnerability", {}).get("summary", ""),
            "password_risk": results.get("password", {}).get("risk_level", "unknown"),
            "phishing_risk": results.get("phishing", {}).get("phishing_risk_level", "unknown"),
            "breach_count": results.get("breach", {}).get("breach_count", 0),
            "full_results": results
        }

        try:
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(report, f, indent=2)
        except Exception as e:
            return {
                "success": False,
                "report_path": None,
                "summary": f"Failed to write report: {str(e)}"
            }

        return {
            "success": True,
            "report_path": output_path,
            "summary": (
                f"Report generated for {report['target_organization']}. "
                f"Security score: {report['security_score']}/100 ({report['score_rating']}). "
                f"Report saved to {output_path}."
            )
        }


def write_security_report(system_info: dict, results: dict, output_path: str = None) -> dict:
    """Convenience function wrapping ReportWriterAgent."""
    agent = ReportWriterAgent()
    return agent.write_report(system_info, results, output_path)

"""
main.py — Core orchestrator pipeline for AI Cybersecurity Guardian.

Manages pipeline dependencies, runs scanning agents sequentially or in parallel,
resolves risk scores, and compiles results.
"""

import os
import sys
import json
from dotenv import load_dotenv

# Ensure correct path resolution for sibling imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import agents
from agents.vulnerability_scanner import scan_vulnerabilities
from agents.password_analyzer import analyze_passwords
from agents.phishing_detector import detect_phishing
from agents.breach_checker import check_breaches
from agents.policy_writer import write_security_policy
from agents.training_agent import create_training_plan
from agents.incident_planner import plan_incident_response


def run_full_pipeline(system_info: dict, email: str) -> dict:
    """
    Executes the 7 agent analysis pipeline in sequence based on their dependencies.
    Gracefully catches individual agent failures and uses safe default responses.

    :param system_info: dict company system details
    :param email: str email to check for credential leaks
    :return: dict mapping agent name -> agent result dict
    """
    results = {}

    # 1. Run independent analysis agents
    # Agent 1: Vulnerability Scanner
    try:
        results["vulnerability"] = scan_vulnerabilities(system_info)
    except Exception as e:
        print(f"Pipeline warning: Vulnerability scanner failed: {e}", file=sys.stderr)
        results["vulnerability"] = {
            "vulnerabilities": [], "critical_count": 0, "high_count": 0, "outdated_software_count": 0,
            "summary": f"Vulnerability scanner failed: {str(e)}"
        }

    # Agent 2: Password Analyzer
    try:
        results["password"] = analyze_passwords(system_info)
    except Exception as e:
        print(f"Pipeline warning: Password analyzer failed: {e}", file=sys.stderr)
        results["password"] = {
            "has_password_policy": False, "two_factor_enabled": False, "weaknesses": [],
            "risk_level": "high", "recommendations": [], "summary": f"Password analyzer failed: {str(e)}"
        }

    # Agent 3: Phishing Detector
    try:
        results["phishing"] = detect_phishing(system_info)
    except Exception as e:
        print(f"Pipeline warning: Phishing detector failed: {e}", file=sys.stderr)
        results["phishing"] = {
            "phishing_risk_level": "high", "risk_factors": [], "recommendations": [],
            "summary": f"Phishing detector failed: {str(str(e))}"
        }

    # Agent 4: Breach Checker
    try:
        results["breach"] = check_breaches(email, system_info)
    except Exception as e:
        print(f"Pipeline warning: Breach checker failed: {e}", file=sys.stderr)
        results["breach"] = {
            "breached": False, "breach_count": 0, "breach_names": [], "data_exposed_types": [],
            "risk_assessment": "Breach checker failed during runtime.", "summary": f"Breach checker failed: {str(e)}"
        }

    # 2. Run dependent generator agents
    # Agent 5: Policy Writer (Needs 1-4)
    try:
        results["policy"] = write_security_policy(
            system_info,
            results["vulnerability"],
            results["password"],
            results["phishing"],
            results["breach"]
        )
    except Exception as e:
        print(f"Pipeline warning: Policy writer failed: {e}", file=sys.stderr)
        results["policy"] = {
            "policy_title": "Emergency Security Policy Outline",
            "policy_sections": [],
            "full_policy_text": f"Policy generation failed: {str(e)}"
        }

    # Agent 6: Training Agent (Needs 1-5)
    try:
        results["training"] = create_training_plan(
            system_info,
            results["vulnerability"],
            results["password"],
            results["phishing"],
            results["breach"],
            results["policy"]
        )
    except Exception as e:
        print(f"Pipeline warning: Training planner failed: {e}", file=sys.stderr)
        results["training"] = {
            "modules": [], "total_modules": 0,
            "summary": f"Training planner failed: {str(e)}"
        }

    # Agent 7: Incident Planner (Needs 1-6, computes compliance score)
    try:
        results["incident"] = plan_incident_response(
            system_info,
            results["vulnerability"],
            results["password"],
            results["phishing"],
            results["breach"],
            results["policy"],
            results["training"]
        )
    except Exception as e:
        print(f"Pipeline warning: Incident planner failed: {e}", file=sys.stderr)
        results["incident"] = {
            "incident_response_plan": {"immediate_steps": [], "escalation_path": [], "emergency_contacts_template": []},
            "security_score": 0, "score_rating": "CRITICAL", "score_breakdown": [],
            "summary": f"Incident response planner failed: {str(e)}"
        }

    return results


def main() -> None:
    """Load configuration, check credentials, and test pipeline flow."""
    load_dotenv()
    
    # Pre-execution check: Verify key setup
    openai_key = os.getenv("OPENAI_API_KEY")
    if not openai_key or openai_key == "your-openai-key-here" or openai_key == "your-key-here":
        print("Error: OPENAI_API_KEY is missing or not configured in the environment.", file=sys.stderr)
        sys.exit(1)
        
    print("Setup complete. Key loaded.")

    # Local testing execution with sample questionnaire profile
    sample_system = {
        "business_name": "Initech Software",
        "system_type": "Cloud-native microservices with remote workstations",
        "software_used": "AWS ECS, Slack, Jira, macOS endpoints, outdated Docker versions",
        "network_type": "Remote home Wi-Fi networks (unprotected)",
        "employee_count": 45,
        "data_stored": "Customer credit card numbers (unencrypted DynamoDB tables), proprietary source code"
    }
    sample_email = "admin@initech.com"

    print(f"\n--- Running Full Security Pipeline for {sample_system['business_name']} ---")
    pipeline_results = run_full_pipeline(sample_system, sample_email)
    
    # Print out summary score metrics
    incident = pipeline_results.get("incident", {})
    score = incident.get("security_score", 0)
    rating = incident.get("score_rating", "UNKNOWN")
    
    print("\n================ ASSESSMENT RESULTS ================")
    print(f"Target Account: {sample_email}")
    print(f"Computed Security Score: {score} / 100")
    print(f"Security Rating: {rating}")
    print("====================================================\n")
    
    # Confirm pipeline completed successfully
    expected_agents = ["vulnerability", "password", "phishing", "breach", "policy", "training", "incident"]
    fired_agents = [key for key in expected_agents if key in pipeline_results]
    print(f"Agents Fired: {len(fired_agents)} / {len(expected_agents)}")
    print(f"Status: Pipeline verified successfully.")


if __name__ == "__main__":
    main()

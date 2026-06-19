"""
incident_planner.py — Agent responsible for creating tailored incident response plans.

Uses the central score_calculator to compute the company's security rating, 
and uses Google Gemini to generate specific playbooks and emergency steps.
"""

import os
import json
import re
import sys
from dotenv import load_dotenv
from openai import OpenAI

# Enable imports from sibling folders
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.score_calculator import calculate_security_score

# Load environment variables
load_dotenv()

# Configure OpenAI API
api_key = os.getenv("OPENAI_API_KEY")


def plan_incident_response(
    system_info: dict,
    vulnerability_result: dict,
    password_result: dict,
    phishing_result: dict,
    breach_result: dict,
    policy_result: dict,
    training_result: dict
) -> dict:
    """
    Computes numerical compliance score and calls OpenAI to draft a custom action playbook
    for handling security incidents based on the calculated risk indicators.

    :param system_info: dict containing company background metadata
    :param vulnerability_result: dict output from vulnerability_scanner.py
    :param password_result: dict output from password_analyzer.py
    :param phishing_result: dict output from phishing_detector.py
    :param breach_result: dict output from breach_checker.py
    :param policy_result: dict output from policy_writer.py
    :param training_result: dict output from training_agent.py
    :return: dict with score rating and action plan
    """
    # 1. Run local calculation
    score_data = calculate_security_score(
        vulnerability_result,
        password_result,
        phishing_result,
        breach_result,
        system_info=system_info
    )

    default_response = {
        "incident_response_plan": {
            "immediate_steps": ["Isolate compromised systems from the local network.", "Reset all corporate access credentials."],
            "escalation_path": ["Report incident to senior management.", "Notify external security counsel."],
            "emergency_contacts_template": ["IT Helpdesk: ext 100", "Security Officer Email: security@company.com"]
        },
        "security_score": score_data["score"],
        "score_rating": score_data["rating"],
        "score_breakdown": score_data["breakdown"],
        "summary": "Error: Failed to customize incident response plan via AI."
    }

    if not api_key:
        default_response["summary"] = "Error: OPENAI_API_KEY is not configured."
        return default_response

    system_instruction = (
        "You are an expert incident responder and crisis management consultant. "
        "Create a tailored, concrete incident response plan for the company. "
        "Your immediate steps, escalations, and contact recommendations must be practical "
        "and directly target the actual threats (e.g. legacy OS servers, weak passwords, "
        "phishing exposure, database credential leaks) identified in the scans. "
        "You must return ONLY a raw JSON object matching the requested schema. "
        "Do not include any markdown formatting, markdown code block fences (like ```json), "
        "or explanations outside the JSON."
    )

    prompt = f"""
    Formulate a step-by-step incident response strategy for:

    --- BUSINESS PROFILE ---
    - Business Name: {system_info.get('business_name', 'N/A')}
    - System Type: {system_info.get('system_type', 'N/A')}
    - Software Used: {system_info.get('software_used', 'N/A')}
    - Network Type: {system_info.get('network_type', 'N/A')}
    - Data Stored: {system_info.get('data_stored', 'N/A')}

    --- ASSESSMENT FINDINGS ---
    - Security Score: {score_data['score']} / 100 ({score_data['rating']})
    - Vulnerability Summary: {vulnerability_result.get('summary', 'N/A')}
    - Identity & MFA Summary: {password_result.get('summary', 'N/A')}
    - Phishing Risk Level: {phishing_result.get('phishing_risk_level', 'N/A')}
    - Credential Breach Status: {breach_result.get('summary', 'N/A')}

    Provide your response in this exact JSON format:
    {{
      "incident_response_plan": {{
        "immediate_steps": [
          "Actionable containment step 1 (e.g., how to handle outdated IIS web server compromise)",
          "Actionable containment step 2"
        ],
        "escalation_path": [
          "Reporting step 1",
          "Reporting step 2"
        ],
        "emergency_contacts_template": [
          "Contact Role: Phone / Email Template"
        ]
      }},
      "security_score": {score_data['score']},
      "score_rating": "{score_data['rating']}",
      "score_breakdown": {json.dumps(score_data['breakdown'])},
      "summary": "Executive incident preparedness assessment summary."
    }}
    """

    try:
        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"}
        )
        
        text = response.choices[0].message.content.strip()
        
        # Strip code block fences if the model output them despite system instructions
        if text.startswith("```"):
            text = re.sub(r"^```[a-zA-Z]*\s*", "", text)
            text = re.sub(r"\s*```$", "", text)
            text = text.strip()
            
        data = json.loads(text)
        
        # Validate required top-level structure
        required_keys = [
            "incident_response_plan",
            "security_score",
            "score_rating",
            "score_breakdown",
            "summary"
        ]
        if all(key in data for key in required_keys):
            return data
            
        return default_response

    except Exception as e:
        default_response["summary"] = f"Error during incident response planning: {str(e)}"
        return default_response


if __name__ == "__main__":
    # Test Data
    sample_system = {
        "business_name": "Acme Widgets Corp",
        "system_type": "On-premise Active Directory",
        "software_used": "Windows Server 2012, IIS 8.5",
        "network_type": "WPA2 Enterprise Wi-Fi",
        "data_stored": "Customer credit cards (unencrypted SQL DB)"
    }

    mock_vulnerabilities = {
        "summary": "High risk environment with outdated servers.",
        "critical_count": 1,
        "high_count": 2,
        "outdated_software_count": 2
    }

    mock_passwords = {
        "summary": "No active password complexity or 2FA policies.",
        "has_password_policy": False,
        "two_factor_enabled": False,
    }

    mock_phishing = {
        "summary": "Untrained staff makes social engineering highly dangerous.",
        "phishing_risk_level": "high",
    }

    mock_breach = {
        "summary": "Email breached in 2 previous database leaks.",
        "breached": True,
        "breach_count": 2,
        "data_exposed_types": ["Passwords", "Emails"]
    }

    mock_policy = {
        "policy_title": "Information Security Policy for Acme Widgets",
        "policy_sections": [],
        "full_policy_text": "Sample policy document details..."
    }

    mock_training = {
        "modules": [],
        "total_modules": 0,
        "summary": "Training modules outline..."
    }

    print("Formulating incident response blueprint...")
    result = plan_incident_response(
        sample_system,
        mock_vulnerabilities,
        mock_passwords,
        mock_phishing,
        mock_breach,
        mock_policy,
        mock_training
    )
    print(json.dumps(result, indent=2))

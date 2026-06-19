"""
training_agent.py — Agent responsible for generating target employee cybersecurity training plans.

Uses Google Gemini to design short training modules to educate staff members on the
specific risks and security weaknesses identified across the system, identity, and phishing scans.
"""

import os
import json
import re
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()

# Configure OpenAI API
api_key = os.getenv("OPENAI_API_KEY")


def create_training_plan(
    system_info: dict,
    vulnerability_result: dict,
    password_result: dict,
    phishing_result: dict,
    breach_result: dict,
    policy_result: dict
) -> dict:
    """
    Creates a customized, actionable training plan with modules tailored directly to 
    mitigate the vulnerabilities, password issues, phishing risks, and exposures discovered.

    :param system_info: dict containing company background metadata
    :param vulnerability_result: dict output from vulnerability_scanner.py
    :param password_result: dict output from password_analyzer.py
    :param phishing_result: dict output from phishing_detector.py
    :param breach_result: dict output from breach_checker.py
    :param policy_result: dict output from policy_writer.py
    :return: dict containing structured training modules
    """
    default_response = {
        "modules": [
            {
                "title": "Basic Security Awareness",
                "duration_minutes": 15,
                "topics": ["Strong Password Creation", "Phishing Awareness"],
                "description": "Training plan generation failed or was bypassed. Establish basic hygiene measures."
            }
        ],
        "total_modules": 1,
        "summary": "Error: Failed to generate employee training modules."
    }

    if not api_key:
        default_response["summary"] = "Error: OPENAI_API_KEY is not configured."
        return default_response

    system_instruction = (
        "You are an expert Security Awareness Training director. "
        "Create 3 to 5 short, impactful employee training modules designed to directly mitigate the security risks "
        "discovered during the recent assessments. Focus on actionable behavior changes. "
        "You must return ONLY a raw JSON object matching the requested schema. "
        "Do not include any markdown formatting, markdown code block fences (like ```json), "
        "or explanations outside the JSON."
    )

    prompt = f"""
    Design employee security training modules based on the following business profile and scan results:

    --- BUSINESS INFO ---
    - Business Name: {system_info.get('business_name', 'N/A')}
    - Employee Count: {system_info.get('employee_count', 'N/A')}
    
    --- FINDINGS & POLICIES ---
    1. Vulnerability Findings: {vulnerability_result.get('summary', 'N/A')}
    2. Identity & Access Findings: {password_result.get('summary', 'N/A')} (Password Policy: {password_result.get('has_password_policy', False)})
    3. Phishing Risk Findings: {phishing_result.get('summary', 'N/A')} (Risk: {phishing_result.get('phishing_risk_level', 'N/A')})
    4. Credential Exposures: {breach_result.get('summary', 'N/A')}
    5. Drafted Policy Title: {policy_result.get('policy_title', 'N/A')}

    Requirements for the training modules:
    - Create 3 to 5 short modules (10-30 minutes each).
    - Map each module directly to the risks. (e.g. if phishing risk is high, design a phishing-recognition module; if passwords are weak, design a password hygiene / MFA adoption module; if credential leaks occurred, design a breach response / safe credential usage module).
    - Ensure topics are specific and concrete.

    Provide your response in this exact JSON format:
    {{
      "modules": [
        {{
          "title": "Module Title (e.g., 'Spotting Spear Phishing in Office 365')",
          "duration_minutes": 15,
          "topics": ["Identifying spoofed email addresses", "Avoiding suspicious links", "Reporting process"],
          "description": "Short explanation of the module's target outcome and format."
        }}
      ],
      "total_modules": 1,
      "summary": "High-level summary of the training rollout timeline and recommended frequency."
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
        required_keys = ["modules", "total_modules", "summary"]
        if all(key in data for key in required_keys):
            return data
            
        return default_response

    except Exception as e:
        default_response["summary"] = f"Error during training module creation: {str(e)}"
        return default_response


if __name__ == "__main__":
    # Test Data
    sample_system = {
        "business_name": "Acme Widgets Corp",
        "employee_count": 120
    }

    mock_vulnerabilities = {
        "summary": "Outdated servers and software versions.",
        "critical_count": 1,
        "high_count": 2,
    }

    mock_passwords = {
        "summary": "No password complexity enforced, 2FA disabled.",
        "has_password_policy": False,
        "two_factor_enabled": False,
    }

    mock_phishing = {
        "summary": "Employees have had no security awareness training.",
        "phishing_risk_level": "high",
    }

    mock_breach = {
        "summary": "Admin email has been compromised in 2 credential breaches.",
        "breached": True,
        "breach_count": 2,
        "data_exposed_types": ["Passwords", "Emails"]
    }

    mock_policy = {
        "policy_title": "Information Security Policy for Acme Widgets",
        "policy_sections": [],
        "full_policy_text": "Sample policy document details..."
    }

    print("Generating corporate security training blueprint...")
    result = create_training_plan(
        sample_system,
        mock_vulnerabilities,
        mock_passwords,
        mock_phishing,
        mock_breach,
        mock_policy
    )
    print(json.dumps(result, indent=2))

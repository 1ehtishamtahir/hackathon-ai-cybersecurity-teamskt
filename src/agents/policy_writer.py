"""
policy_writer.py — Agent responsible for drafting custom, business-specific security policies.

Aggregates vulnerability profiles, identity risk assessments, phishing susceptibility, 
and breach findings, using OpenAI GPT-4o-mini to draft tailored mitigation policy documents.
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


def write_security_policy(
    system_info: dict,
    vulnerability_result: dict,
    password_result: dict,
    phishing_result: dict,
    breach_result: dict
) -> dict:
    """
    Drafts a highly customized, actionable security policy document by joining findings
    from the prior four assessments using OpenAI GPT-4o-mini.

    :param system_info: dict containing company background metadata
    :param vulnerability_result: dict output from vulnerability_scanner.py
    :param password_result: dict output from password_analyzer.py
    :param phishing_result: dict output from phishing_detector.py
    :param breach_result: dict output from breach_checker.py
    :return: dict containing structured security policy sections
    """
    default_response = {
        "policy_title": "Security Policy and Mitigation Blueprint",
        "policy_sections": [
            {
                "heading": "Introduction & Scope",
                "content": "A policy document could not be automatically generated. Please configure API access."
            }
        ],
        "full_policy_text": "A policy document could not be automatically generated. Please configure API access."
    }

    if not api_key:
        default_response["policy_sections"][0]["content"] = "Error: OPENAI_API_KEY is not configured."
        default_response["full_policy_text"] = "Error: OPENAI_API_KEY is not configured."
        return default_response

    system_instruction = (
        "You are a professional Chief Information Security Officer (CISO) and policy writer. "
        "Create a highly tailored, actionable, and concrete corporate security policy. "
        "Do not write generic boilerplates or filler. Reference the specific vulnerabilities, "
        "credential exposures, team counts, and software/networks mentioned in the reports. "
        "You must return ONLY a raw JSON object matching the requested schema. "
        "Do not include any markdown formatting, markdown code block fences (like ```json), "
        "or explanations outside the JSON."
    )

    prompt = f"""
    Draft a custom security policy for the following business based on its profile and recent security scans:

    --- BUSINESS INFO ---
    - Business Name: {system_info.get('business_name', 'N/A')}
    - System Type: {system_info.get('system_type', 'N/A')}
    - Software Used: {system_info.get('software_used', 'N/A')}
    - Network Type: {system_info.get('network_type', 'N/A')}
    - Employee Count: {system_info.get('employee_count', 'N/A')}
    - Data Stored: {system_info.get('data_stored', 'N/A')}

    --- RECENT FINDINGS ---
    1. Vulnerability Profile:
       - Summary: {vulnerability_result.get('summary', 'N/A')}
       - Critical issues: {vulnerability_result.get('critical_count', 0)}
       - High issues: {vulnerability_result.get('high_count', 0)}
       
    2. Identity & Password Security:
       - Summary: {password_result.get('summary', 'N/A')}
       - Password Policy Enforced: {password_result.get('has_password_policy', False)}
       - 2FA/MFA Enforced: {password_result.get('two_factor_enabled', False)}
       
    3. Phishing Susceptibility:
       - Summary: {phishing_result.get('summary', 'N/A')}
       - Threat level: {phishing_result.get('phishing_risk_level', 'N/A')}
       
    4. Credential Breach Exposure:
       - Summary: {breach_result.get('summary', 'N/A')}
       - Breached: {breach_result.get('breached', False)} (Found in {breach_result.get('breach_count', 0)} compromises)
       - Data classes exposed: {', '.join(breach_result.get('data_exposed_types', [])) or 'None'}

    Requirements for the drafted policy:
    - Target specific remediation actions for their outdated software, missing MFA, phishing training, or breached accounts.
    - Organize it into 3 to 5 logical policy sections (e.g. "Credential and Identity Guidelines", "Software Lifecycle and Patch Management", "Physical and Local Network Access Controls").
    - Format 'full_policy_text' as a cohesive, beautifully structured text document combining all section headings and contents.

    Provide your response in this exact JSON format:
    {{
      "policy_title": "Descriptive, tailored title (e.g., 'Information Security Policy for Acme Widgets')",
      "policy_sections": [
        {{
          "heading": "Section Heading (e.g., '1. Password and MFA Requirements')",
          "content": "Specific policy statement and mandatory practices regarding identity controls."
        }},
        {{
          "heading": "Section Heading (e.g., '2. Patch Management')",
          "content": "Specific rules for updating legacy OS and applications."
        }}
      ],
      "full_policy_text": "The entire combined policy text. Combine sections with clear formatting, line breaks, and headers so it reads like a professional document."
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
        required_keys = ["policy_title", "policy_sections", "full_policy_text"]
        if all(key in data for key in required_keys):
            return data
            
        return default_response

    except Exception as e:
        default_response["policy_sections"][0]["content"] = f"Error during policy drafting: {str(e)}"
        default_response["full_policy_text"] = f"Error during policy drafting: {str(e)}"
        return default_response


if __name__ == "__main__":
    # Test Data
    sample_system = {
        "business_name": "Acme Widgets Corp",
        "system_type": "On-premise Active Directory",
        "software_used": "Windows Server 2012 (outdated), IIS 8.5",
        "network_type": "WPA2 Enterprise Wi-Fi",
        "employee_count": 120,
        "data_stored": "Customer credit cards"
    }

    mock_vulnerabilities = {
        "summary": "High risk environment with outdated IIS web servers and Windows Server OS.",
        "critical_count": 1,
        "high_count": 2,
    }

    mock_passwords = {
        "summary": "No active policy or 2FA configured. Users choose weak passwords.",
        "has_password_policy": False,
        "two_factor_enabled": False,
    }

    mock_phishing = {
        "summary": "Large staff team without training makes social engineering highly dangerous.",
        "phishing_risk_level": "high",
    }

    mock_breach = {
        "summary": "Email checked was compromised in 2 previous public database leaks.",
        "breached": True,
        "breach_count": 2,
        "data_exposed_types": ["Passwords", "Email addresses", "Username"]
    }

    print("Drafting security policy plan...")
    result = write_security_policy(
        sample_system, 
        mock_vulnerabilities, 
        mock_passwords, 
        mock_phishing, 
        mock_breach
    )
    print(json.dumps(result, indent=2))

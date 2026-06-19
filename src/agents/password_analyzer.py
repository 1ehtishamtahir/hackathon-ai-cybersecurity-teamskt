"""
password_analyzer.py — Agent responsible for analyzing password policies and identity risks.

Uses Google Gemini to analyze system descriptions, check password strength policies, 
evaluate MFA usage, and provide actionable identity security recommendations.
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


def analyze_passwords(system_info: dict) -> dict:
    """
    Calls OpenAI to analyze the business's identity access control, password policy,
    and authentication configurations, returning a structured JSON risk profile.

    :param system_info: dict containing system metadata (e.g. software, network, policies, data_stored)
    :return: dict with password/auth risk profile
    """
    default_response = {
        "has_password_policy": False,
        "two_factor_enabled": False,
        "weaknesses": [],
        "risk_level": "high",
        "recommendations": [],
        "summary": "Error: Failed to perform password policy assessment or parse AI response."
    }

    if not api_key:
        default_response["summary"] = "Error: OPENAI_API_KEY is not configured."
        return default_response

    system_instruction = (
        "You are an expert cybersecurity identity and access management (IAM) analyst. "
        "Analyze the provided business details and determine password policy presence, "
        "two-factor authentication (2FA/MFA) enablement, authentication weaknesses, "
        "overall identity risk level, and mitigation recommendations. "
        "You must return ONLY a raw JSON object matching the requested schema. "
        "Do not include any markdown formatting, markdown code block fences (like ```json), "
        "or explanations outside the JSON."
    )

    prompt = f"""
    Analyze the following system information regarding identity security, password strength, and authentication:
    - Business Name: {system_info.get('business_name', 'N/A')}
    - System Type: {system_info.get('system_type', 'N/A')}
    - Software Used: {system_info.get('software_used', 'N/A')}
    - Network Type: {system_info.get('network_type', 'N/A')}
    - Employee Count: {system_info.get('employee_count', 'N/A')}
    - Data Stored: {system_info.get('data_stored', 'N/A')}
    - Auth Context: {system_info.get('auth_context', 'No authentication details specified in input.')}

    If authentication details or MFA policies are not explicitly mentioned in the info above, 
    make a reasonable risk-based assumption based on the employee size, software, and systems, 
    and document this assumption clearly in the "summary" field.

    Provide a structured password security profile in this exact JSON format:
    {{
      "has_password_policy": true_or_false,
      "two_factor_enabled": true_or_false,
      "weaknesses": ["Weakness details 1", "Weakness details 2"],
      "risk_level": "low" or "medium" or "high",
      "recommendations": ["Recommendation 1", "Recommendation 2"],
      "summary": "Overall identity security assessment summary explaining assumptions made."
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
            "has_password_policy", 
            "two_factor_enabled", 
            "weaknesses", 
            "risk_level", 
            "recommendations", 
            "summary"
        ]
        if all(key in data for key in required_keys):
            return data
            
        return default_response

    except Exception as e:
        # Fallback to safe default
        default_response["summary"] = f"Error during password analysis: {str(e)}"
        return default_response


if __name__ == "__main__":
    # Sample data for testing
    sample_system = {
        "business_name": "Acme Widgets Corp",
        "system_type": "On-premise active directory and remote endpoints",
        "software_used": "Windows Server 2012, Office 365",
        "network_type": "WPA2 Enterprise Wi-Fi",
        "employee_count": 120,
        "data_stored": "Customer records",
        "auth_context": "We use basic active directory logins. We don't have 2FA set up yet, and employees choose their own 8-character passwords."
    }
    
    print("Running sample password analysis...")
    result = analyze_passwords(sample_system)
    print(json.dumps(result, indent=2))

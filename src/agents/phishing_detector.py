"""
phishing_detector.py — Agent responsible for assessing social engineering and phishing vulnerabilities.

Uses Google Gemini to analyze organizational parameters (size, software stack, network setup)
and assess potential susceptibility to phishing and email-based attacks.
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


def detect_phishing(system_info: dict) -> dict:
    """
    Calls OpenAI to assess the phishing and social engineering risk level of a business
    based on team size, network setups, software systems, and policies.

    :param system_info: dict containing system metadata (e.g. employee_count, network_type, software_used)
    :return: dict with phishing risk assessment
    """
    default_response = {
        "phishing_risk_level": "medium",
        "risk_factors": [],
        "recommendations": [],
        "summary": "Error: Failed to perform phishing risk assessment or parse AI response."
    }

    if not api_key:
        default_response["summary"] = "Error: OPENAI_API_KEY is not configured."
        return default_response

    system_instruction = (
        "You are an expert cybersecurity awareness and social engineering defense consultant. "
        "Analyze the provided business details and determine their susceptibility to phishing attacks, "
        "identifying key organizational/technical risk factors, overall risk level, "
        "and training/technological recommendations. "
        "You must return ONLY a raw JSON object matching the requested schema. "
        "Do not include any markdown formatting, markdown code block fences (like ```json), "
        "or explanations outside the JSON."
    )

    prompt = f"""
    Analyze the phishing vulnerability profile for the following business:
    - Business Name: {system_info.get('business_name', 'N/A')}
    - System Type: {system_info.get('system_type', 'N/A')}
    - Software Used: {system_info.get('software_used', 'N/A')}
    - Network Type: {system_info.get('network_type', 'N/A')}
    - Employee Count: {system_info.get('employee_count', 'N/A')}
    - Data Stored: {system_info.get('data_stored', 'N/A')}
    - Training Context: {system_info.get('training_context', 'No phishing training information specified.')}

    Base your assessment heavily on the interactions between employee_count, network_type, and software_used.
    For instance, larger teams, shared/guest/hybrid networks, and legacy/outdated software (like old email clients)
    substantially compound phishing risks.

    Provide a structured phishing security profile in this exact JSON format:
    {{
      "phishing_risk_level": "low" or "medium" or "high",
      "risk_factors": ["Risk factor 1", "Risk factor 2"],
      "recommendations": ["Recommendation 1", "Recommendation 2"],
      "summary": "Overall assessment of social engineering susceptibility and team readiness."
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
            "phishing_risk_level",
            "risk_factors",
            "recommendations",
            "summary"
        ]
        if all(key in data for key in required_keys):
            return data
            
        return default_response

    except Exception as e:
        # Fallback to safe default
        default_response["summary"] = f"Error during phishing analysis: {str(e)}"
        return default_response


if __name__ == "__main__":
    # Sample data for testing
    sample_system = {
        "business_name": "Acme Widgets Corp",
        "system_type": "Remote hybrid workplace",
        "software_used": "Outlook 2013 (unsupported), Office 365, Slack",
        "network_type": "Public Home Wi-Fi / VPN occasionally",
        "employee_count": 450,
        "data_stored": "Customer PII, Financial data",
        "training_context": "We haven't done any formal security training or phishing simulations in the last 2 years."
    }
    
    print("Running sample phishing detection scan...")
    result = detect_phishing(sample_system)
    print(json.dumps(result, indent=2))

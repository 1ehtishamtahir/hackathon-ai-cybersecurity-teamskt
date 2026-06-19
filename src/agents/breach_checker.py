"""
breach_checker.py — Agent responsible for checking email breach history using HaveIBeenPwned.

Queries HaveIBeenPwned API and uses Google Gemini to analyze exposure impact and offer
context-aware mitigation recommendations.
"""

import os
import json
import re
import requests
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()

# Configure OpenAI API
api_key = os.getenv("OPENAI_API_KEY")

# Configure HIBP API Key
hibp_key = os.getenv("HIBP_API_KEY")


def check_breaches(email: str, system_info: dict) -> dict:
    """
    Checks if an email address has been compromised in database breaches using HaveIBeenPwned,
    then evaluates the risk using OpenAI GPT-4o-mini based on the company's system information.

    :param email: str email to check
    :param system_info: dict containing system metadata (e.g. software, data stored, etc.)
    :return: dict with breach details and risk assessment
    """
    default_response = {
        "breached": False,
        "breach_count": 0,
        "breach_names": [],
        "data_exposed_types": [],
        "risk_assessment": "Assessment unavailable due to system setup error.",
        "summary": "Could not check breach status or verify credentials."
    }

    raw_breaches = []
    
    # Step 1: Query HaveIBeenPwned API
    try:
        url = f"https://haveibeenpwned.com/api/v3/breachedaccount/{email}"
        headers = {
            "User-Agent": "AI-Cybersecurity-Guardian",
        }
        if hibp_key:
            headers["hibp-api-key"] = hibp_key

        # Set a reasonable timeout so we don't block indefinitely
        response = requests.get(url, headers=headers, timeout=10)

        if response.status_code == 200:
            raw_breaches = response.json()
        elif response.status_code == 404:
            # 404 explicitly means not breached
            raw_breaches = []
        else:
            # Soft failure: HIBP requires paid keys, 401/403/429 are common.
            # We treat this as a soft failure and inform the user.
            default_response["summary"] = f"HIBP lookup returned status {response.status_code}. (Possible rate limit or missing API key)."
            raw_breaches = None

    except Exception as e:
        # Network error or other API issues are treated as a soft failure
        default_response["summary"] = f"HIBP lookup failed: {str(e)}"
        raw_breaches = None

    # Determine status if API lookup failed
    if raw_breaches is None:
        return default_response

    breached = len(raw_breaches) > 0
    breach_names = [b.get("Name", "Unknown") for b in raw_breaches]
    
    # Extract unique data classes exposed across all breaches
    data_exposed_set = set()
    for b in raw_breaches:
        for dc in b.get("DataClasses", []):
            data_exposed_set.add(dc)
    data_exposed_types = list(data_exposed_set)

    # Step 2: Use OpenAI to contextualize the breach history
    if not api_key:
        return {
            "breached": breached,
            "breach_count": len(raw_breaches),
            "breach_names": breach_names,
            "data_exposed_types": data_exposed_types,
            "risk_assessment": "OpenAI API key not configured. Cannot perform LLM analysis.",
            "summary": f"Email has been found in {len(raw_breaches)} breaches." if breached else "Email is clean."
        }

    system_instruction = (
        "You are an expert cybersecurity response engineer and threat analyst. "
        "Your job is to look at a user's database breach report (from HaveIBeenPwned) and their company system profile, "
        "then write a plain-language risk assessment and summary that a business owner can understand. "
        "Identify how exposure of these data classes increases risks given their system profile (e.g. if credentials "
        "were leaked, and they use basic on-prem Active Directory without MFA). "
        "You must return ONLY a raw JSON object matching the requested schema. "
        "Do not include any markdown formatting, markdown code block fences (like ```json), "
        "or explanations outside the JSON."
    )

    prompt = f"""
    Analyze the threat profile for this email compromise:
    - Email Checked: {email}
    - Breaches Found: {json.dumps(raw_breaches, indent=1)}
    
    Company Context:
    - Business Name: {system_info.get('business_name', 'N/A')}
    - System Type: {system_info.get('system_type', 'N/A')}
    - Software Used: {system_info.get('software_used', 'N/A')}
    - Network Type: {system_info.get('network_type', 'N/A')}
    - Data Stored: {system_info.get('data_stored', 'N/A')}

    Provide your response in this exact JSON format:
    {{
      "breached": {str(breached).lower()},
      "breach_count": {len(raw_breaches)},
      "breach_names": {json.dumps(breach_names)},
      "data_exposed_types": {json.dumps(data_exposed_types)},
      "risk_assessment": "Explain what these specific data breaches mean for the company's systems and data.",
      "summary": "A friendly 1-2 sentence executive summary of the threat level."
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
        required_keys = ["breached", "breach_count", "breach_names", "data_exposed_types", "risk_assessment", "summary"]
        if all(key in data for key in required_keys):
            return data
            
        return {
            "breached": breached,
            "breach_count": len(raw_breaches),
            "breach_names": breach_names,
            "data_exposed_types": data_exposed_types,
            "risk_assessment": "Could not format risk assessment cleanly.",
            "summary": f"Detected in {len(raw_breaches)} breaches."
        }

    except Exception as e:
        return {
            "breached": breached,
            "breach_count": len(raw_breaches),
            "breach_names": breach_names,
            "data_exposed_types": data_exposed_types,
            "risk_assessment": f"Error during OpenAI analysis: {str(e)}",
            "summary": f"Email found in {len(raw_breaches)} breaches."
        }


if __name__ == "__main__":
    # Test data
    sample_email = "test@example.com"
    sample_system = {
        "business_name": "Acme Widgets Corp",
        "system_type": "On-premise active directory",
        "software_used": "Windows Server 2012, Exchange 2013",
        "network_type": "WPA2 Enterprise Wi-Fi",
        "data_stored": "Customer credit cards, PII"
    }
    
    print(f"Checking breaches for '{sample_email}'...")
    result = check_breaches(sample_email, sample_system)
    print(json.dumps(result, indent=2))

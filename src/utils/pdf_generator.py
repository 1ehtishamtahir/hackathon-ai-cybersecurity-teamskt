"""
pdf_generator.py — Utility module for compiling cybersecurity assessments into a PDF report.

Uses fpdf2 to build a readable, structured multi-page PDF document summarizing
vulnerabilities, password security, phishing readiness, breaches, policy drafts,
training requirements, and incident playbooks.
"""

import os
import sys
from fpdf import FPDF

# Add workspace src directory to path if run as main script
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def sanitize_text(text: str) -> str:
    """
    Cleans string inputs to prevent fpdf2 encoding crashes.
    Strips emojis and maps non-Latin-1 characters to safe ASCII/Latin-1 fallback characters.

    :param text: input text
    :return: cleaned text encoding-safe for Latin-1 core fonts
    """
    if not text:
        return ""
    if not isinstance(text, str):
        text = str(text)

    # Dictionary mapping common non-Latin1 or special Unicode characters to safe alternatives
    replacements = {
        "\u2013": "-",   # En-dash
        "\u2014": "-",   # Em-dash
        "\u2018": "'",   # Left single quote
        "\u2019": "'",   # Right single quote
        "\u201c": '"',   # Left double quote
        "\u201d": '"',   # Right double quote
        "\u2022": "* ",  # Bullet symbol
        "\u2026": "...", # Ellipsis
        "\u200b": "",    # Zero-width space
        "\u2192": "->",  # Arrow
        "\u20ac": "EUR", # Euro
        "\u00a0": " ",   # Non-breaking space
    }
    
    for uni_char, safe_char in replacements.items():
        text = text.replace(uni_char, safe_char)

    # Encode with 'ignore' to drop any remaining unmapped symbols (e.g. emojis/Urdu script)
    return text.encode("latin-1", "ignore").decode("latin-1")


class CybersecurityReportPDF(FPDF):
    """Custom FPDF layout with basic header and footer structures."""
    
    def header(self):
        # We only print the header after the title page (page > 1)
        if self.page_no() > 1:
            self.set_font("Helvetica", "I", 8)
            self.set_text_color(128, 128, 128)
            self.cell(0, 10, sanitize_text("AI Cybersecurity Guardian - Assessment Report"), border=0, ln=1, align="R")
            self.ln(5)

    def footer(self):
        if self.page_no() > 1:
            self.set_y(-15)
            self.set_font("Helvetica", "I", 8)
            self.set_text_color(128, 128, 128)
            self.cell(0, 10, sanitize_text(f"Page {self.page_no()}"), border=0, align="C")


def generate_report(
    system_info: dict,
    all_agent_results: dict,
    output_path: str = "outputs/reports/security_report.pdf"
) -> str:
    """
    Generates a structured, multi-page security audit PDF document based on findings
    from the six agents and score calculations.

    :param system_info: dict containing company background metadata
    :param all_agent_results: dict mapping agent names to their outputs
    :param output_path: target file path for the PDF report
    :return: generated report file path
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    pdf = CybersecurityReportPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    
    # ── Page 1: Title & Score Cover ──
    try:
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 24)
        pdf.set_text_color(30, 41, 59) # Slate Dark
        
        pdf.ln(30)
        pdf.multi_cell(pdf.epw, 10, sanitize_text("AI CYBERSECURITY GUARDIAN"), align="C")
        pdf.set_font("Helvetica", "", 16)
        pdf.multi_cell(pdf.epw, 8, sanitize_text("System Risk Audit & Security Policy Blueprint"), align="C")
        pdf.ln(15)
        
        # Draw Divider
        pdf.line(pdf.l_margin, pdf.get_y(), pdf.w - pdf.r_margin, pdf.get_y())
        pdf.ln(15)
        
        # Business Info
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(40, 7, sanitize_text("Business Name:"), ln=0)
        pdf.set_font("Helvetica", "", 12)
        pdf.cell(0, 7, sanitize_text(system_info.get("business_name", "N/A")), ln=1)
        
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(40, 7, sanitize_text("System Profile:"), ln=0)
        pdf.set_font("Helvetica", "", 12)
        pdf.cell(0, 7, sanitize_text(system_info.get("system_type", "N/A")), ln=1)
        
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(40, 7, sanitize_text("Employee Count:"), ln=0)
        pdf.set_font("Helvetica", "", 12)
        pdf.cell(0, 7, sanitize_text(str(system_info.get("employee_count", "N/A"))), ln=1)
        
        pdf.ln(20)

        # Retrieve incident or calculator score
        incident_res = all_agent_results.get("incident", {})
        score = incident_res.get("security_score", 100)
        rating = incident_res.get("score_rating", "SECURE").upper()
        
        # Color profile matching rating levels
        # 90-100: Green, 70-89: Yellow/Orange, 50-69: Orange/Red, 0-49: Red
        if rating == "SECURE":
            r_col, g_col, b_col = 34, 197, 94   # Green
        elif "MODERATE" in rating:
            r_col, g_col, b_col = 234, 179, 8   # Orange-yellow
        elif "HIGH" in rating:
            r_col, g_col, b_col = 249, 115, 22  # Orange
        else:
            r_col, g_col, b_col = 239, 68, 68   # Red

        # Render Score Block
        pdf.set_fill_color(r_col, g_col, b_col)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Helvetica", "B", 18)
        pdf.cell(pdf.epw, 15, sanitize_text(f"SECURITY POSTURE SCORE: {score} / 100"), fill=True, ln=1, align="C")
        pdf.cell(pdf.epw, 12, sanitize_text(f"STATUS: {rating}"), fill=True, ln=1, align="C")
        
        # Reset colors
        pdf.set_text_color(0, 0, 0)
        pdf.ln(20)

    except Exception as e:
        print(f"Error printing cover page: {e}")

    # ── Section 2: Vulnerability Scanner Results ──
    try:
        vuln_res = all_agent_results.get("vulnerability", {})
        if vuln_res:
            pdf.add_page()
            pdf.set_font("Helvetica", "B", 16)
            pdf.cell(0, 10, sanitize_text("1. Vulnerability & System Audit"), ln=1)
            pdf.ln(2)
            
            pdf.set_font("Helvetica", "", 10)
            pdf.multi_cell(pdf.epw, 5, sanitize_text(f"Summary: {vuln_res.get('summary', '')}"))
            pdf.ln(5)
            
            # List vulnerabilities
            vulnerabilities = vuln_res.get("vulnerabilities", [])
            if vulnerabilities:
                pdf.set_font("Helvetica", "B", 11)
                pdf.cell(0, 7, sanitize_text("Detected Risks:"), ln=1)
                for v in vulnerabilities:
                    pdf.set_font("Helvetica", "B", 10)
                    pdf.cell(0, 6, sanitize_text(f"* {v.get('name', 'Vulnerability')} [{v.get('severity', 'medium').upper()}]"), ln=1)
                    pdf.set_font("Helvetica", "", 9)
                    pdf.multi_cell(pdf.epw, 4, sanitize_text(f"  Description: {v.get('description', '')}"))
                    pdf.multi_cell(pdf.epw, 4, sanitize_text(f"  Remediation: {v.get('recommendation', '')}"))
                    pdf.ln(3)
    except Exception as e:
        print(f"Error printing vulnerability report section: {e}")

    # ── Section 3: Identity & Access Management ──
    try:
        pass_res = all_agent_results.get("password", {})
        if pass_res:
            pdf.add_page()
            pdf.set_font("Helvetica", "B", 16)
            pdf.cell(0, 10, sanitize_text("2. Password & Identity Control Assessment"), ln=1)
            pdf.ln(2)
            
            pdf.set_font("Helvetica", "B", 10)
            pdf.cell(70, 7, sanitize_text("Password Policy Configured:"), ln=0)
            pdf.set_font("Helvetica", "", 10)
            pdf.cell(0, 7, sanitize_text(str(pass_res.get("has_password_policy", False))), ln=1)
            
            pdf.set_font("Helvetica", "B", 10)
            pdf.cell(70, 7, sanitize_text("Multi-Factor Auth (2FA) Configured:"), ln=0)
            pdf.set_font("Helvetica", "", 10)
            pdf.cell(0, 7, sanitize_text(str(pass_res.get("two_factor_enabled", False))), ln=1)
            
            pdf.set_font("Helvetica", "B", 10)
            pdf.cell(70, 7, sanitize_text("Assessed Risk Level:"), ln=0)
            pdf.set_font("Helvetica", "", 10)
            pdf.cell(0, 7, sanitize_text(str(pass_res.get("risk_level", "high")).upper()), ln=1)
            pdf.ln(4)
            
            pdf.set_font("Helvetica", "", 10)
            pdf.multi_cell(pdf.epw, 5, sanitize_text(f"Analysis Summary: {pass_res.get('summary', '')}"))
            pdf.ln(5)

            weaknesses = pass_res.get("weaknesses", [])
            if weaknesses:
                pdf.set_font("Helvetica", "B", 11)
                pdf.cell(0, 7, sanitize_text("Key Identity Weaknesses:"), ln=1)
                pdf.set_font("Helvetica", "", 10)
                for w in weaknesses:
                    pdf.multi_cell(pdf.epw, 5, sanitize_text(f"* {w}"))
                pdf.ln(5)
                
            recs = pass_res.get("recommendations", [])
            if recs:
                pdf.set_font("Helvetica", "B", 11)
                pdf.cell(0, 7, sanitize_text("Recommended Controls:"), ln=1)
                pdf.set_font("Helvetica", "", 10)
                for r in recs:
                    pdf.multi_cell(pdf.epw, 5, sanitize_text(f"* {r}"))
    except Exception as e:
        print(f"Error printing password assessment section: {e}")

    # ── Section 4: Social Engineering & Phishing Risks ──
    try:
        phish_res = all_agent_results.get("phishing", {})
        if phish_res:
            pdf.add_page()
            pdf.set_font("Helvetica", "B", 16)
            pdf.cell(0, 10, sanitize_text("3. Phishing Vulnerability Audit"), ln=1)
            pdf.ln(2)
            
            pdf.set_font("Helvetica", "B", 10)
            pdf.cell(70, 7, sanitize_text("Phishing Susceptibility Level:"), ln=0)
            pdf.set_font("Helvetica", "", 10)
            pdf.cell(0, 7, sanitize_text(str(phish_res.get("phishing_risk_level", "medium")).upper()), ln=1)
            pdf.ln(4)
            
            pdf.set_font("Helvetica", "", 10)
            pdf.multi_cell(pdf.epw, 5, sanitize_text(f"Summary: {phish_res.get('summary', '')}"))
            pdf.ln(5)

            factors = phish_res.get("risk_factors", [])
            if factors:
                pdf.set_font("Helvetica", "B", 11)
                pdf.cell(0, 7, sanitize_text("Social Engineering Risk Factors:"), ln=1)
                pdf.set_font("Helvetica", "", 10)
                for f in factors:
                    pdf.multi_cell(pdf.epw, 5, sanitize_text(f"* {f}"))
                pdf.ln(5)
    except Exception as e:
        print(f"Error printing phishing assessment section: {e}")

    # ── Section 5: Credential Leak Checks ──
    try:
        breach_res = all_agent_results.get("breach", {})
        if breach_res:
            pdf.add_page()
            pdf.set_font("Helvetica", "B", 16)
            pdf.cell(0, 10, sanitize_text("4. Public Data Breach Audit"), ln=1)
            pdf.ln(2)
            
            pdf.set_font("Helvetica", "B", 10)
            pdf.cell(70, 7, sanitize_text("Known Exposures Found:"), ln=0)
            pdf.set_font("Helvetica", "", 10)
            pdf.cell(0, 7, sanitize_text(str(breach_res.get("breached", False))), ln=1)
            
            pdf.set_font("Helvetica", "B", 10)
            pdf.cell(70, 7, sanitize_text("Database Breach Count:"), ln=0)
            pdf.set_font("Helvetica", "", 10)
            pdf.cell(0, 7, sanitize_text(str(breach_res.get("breach_count", 0))), ln=1)
            pdf.ln(4)
            
            pdf.set_font("Helvetica", "", 10)
            pdf.multi_cell(pdf.epw, 5, sanitize_text(f"Breach Impact Summary: {breach_res.get('summary', '')}"))
            pdf.ln(4)
            
            exposed = breach_res.get("data_exposed_types", [])
            if exposed:
                pdf.set_font("Helvetica", "B", 11)
                pdf.cell(0, 7, sanitize_text("Exposed Credential / PII Types:"), ln=1)
                pdf.set_font("Helvetica", "", 10)
                pdf.multi_cell(pdf.epw, 5, sanitize_text(", ".join(exposed)))
                pdf.ln(5)
                
            pdf.set_font("Helvetica", "B", 11)
            pdf.cell(0, 7, sanitize_text("Breach Risk Assessment:"), ln=1)
            pdf.set_font("Helvetica", "", 10)
            pdf.multi_cell(pdf.epw, 5, sanitize_text(breach_res.get("risk_assessment", "")))
    except Exception as e:
        print(f"Error printing breach checker section: {e}")

    # ── Section 6: Tailored Corporate Security Policy ──
    try:
        policy_res = all_agent_results.get("policy", {})
        if policy_res:
            pdf.add_page()
            pdf.set_font("Helvetica", "B", 16)
            pdf.cell(0, 10, sanitize_text("5. Custom Information Security Policy"), ln=1)
            pdf.ln(2)
            
            pdf.set_font("Helvetica", "B", 12)
            pdf.cell(0, 7, sanitize_text(policy_res.get("policy_title", "Draft Policy")), ln=1)
            pdf.ln(3)
            
            # Print sections
            sections = policy_res.get("policy_sections", [])
            if sections:
                for s in sections:
                    pdf.set_font("Helvetica", "B", 10)
                    pdf.cell(0, 6, sanitize_text(s.get("heading", "")), ln=1)
                    pdf.set_font("Helvetica", "", 10)
                    pdf.multi_cell(pdf.epw, 5, sanitize_text(s.get("content", "")))
                    pdf.ln(4)
            else:
                # Use fallback text
                pdf.set_font("Helvetica", "", 10)
                pdf.multi_cell(pdf.epw, 5, sanitize_text(policy_res.get("full_policy_text", "")))
    except Exception as e:
        print(f"Error printing security policy section: {e}")

    # ── Section 7: Employee Training Blueprint ──
    try:
        train_res = all_agent_results.get("training", {})
        if train_res:
            pdf.add_page()
            pdf.set_font("Helvetica", "B", 16)
            pdf.cell(0, 10, sanitize_text("6. Security Awareness Training Curriculum"), ln=1)
            pdf.ln(2)
            
            pdf.set_font("Helvetica", "", 10)
            pdf.multi_cell(pdf.epw, 5, sanitize_text(train_res.get("summary", "")))
            pdf.ln(5)

            modules = train_res.get("modules", [])
            if modules:
                for m in modules:
                    pdf.set_font("Helvetica", "B", 11)
                    title_text = f"* {m.get('title', 'Module')} ({m.get('duration_minutes', 15)} mins)"
                    pdf.cell(0, 6, sanitize_text(title_text), ln=1)
                    
                    pdf.set_font("Helvetica", "I", 9)
                    pdf.multi_cell(pdf.epw, 4, sanitize_text(f"  Objectives: {m.get('description', '')}"))
                    
                    pdf.set_font("Helvetica", "", 9)
                    topics_str = ", ".join(m.get("topics", []))
                    pdf.multi_cell(pdf.epw, 4, sanitize_text(f"  Key Topics Covered: {topics_str}"))
                    pdf.ln(4)
    except Exception as e:
        print(f"Error printing training roadmap section: {e}")

    # ── Section 8: Incident Response Plan ──
    try:
        incident_res = all_agent_results.get("incident", {})
        if incident_res:
            pdf.add_page()
            pdf.set_font("Helvetica", "B", 16)
            pdf.cell(0, 10, sanitize_text("7. Incident Response Action Playbook"), ln=1)
            pdf.ln(2)
            
            pdf.set_font("Helvetica", "", 10)
            pdf.multi_cell(pdf.epw, 5, sanitize_text(incident_res.get("summary", "")))
            pdf.ln(4)
            
            plan = incident_res.get("incident_response_plan", {})
            if plan:
                pdf.set_font("Helvetica", "B", 11)
                pdf.cell(0, 6, sanitize_text("Immediate Containment Actions:"), ln=1)
                pdf.set_font("Helvetica", "", 10)
                for step in plan.get("immediate_steps", []):
                    pdf.multi_cell(pdf.epw, 5, sanitize_text(f"- {step}"))
                pdf.ln(4)
                
                pdf.set_font("Helvetica", "B", 11)
                pdf.cell(0, 6, sanitize_text("Internal Escalation Channels:"), ln=1)
                pdf.set_font("Helvetica", "", 10)
                for esc in plan.get("escalation_path", []):
                    pdf.multi_cell(pdf.epw, 5, sanitize_text(f"- {esc}"))
                pdf.ln(4)
                
                pdf.set_font("Helvetica", "B", 11)
                pdf.cell(0, 6, sanitize_text("Emergency Team Contacts:"), ln=1)
                pdf.set_font("Helvetica", "", 10)
                for contact in plan.get("emergency_contacts_template", []):
                    pdf.multi_cell(pdf.epw, 5, sanitize_text(f"- {contact}"))
    except Exception as e:
        print(f"Error printing incident response playbook section: {e}")

    # Write document to output target
    try:
        pdf.output(output_path)
    except Exception as e:
        print(f"Critical Error: Failed writing final PDF output to {output_path}: {e}")

    return output_path


if __name__ == "__main__":
    # Test compilation block
    test_info = {
        "business_name": "Acme Widgets Corp",
        "system_type": "On-premise Active Directory",
        "employee_count": 120
    }
    
    test_results = {
        "vulnerability": {"summary": "Outdated Server OS and IIS vulnerabilities detected.", "vulnerabilities": []},
        "password": {"has_password_policy": False, "two_factor_enabled": False, "summary": "Identified credentials weakness."},
        "phishing": {"phishing_risk_level": "high", "summary": "High risk team profile."},
        "breach": {"breached": True, "breach_count": 2, "data_exposed_types": ["Passwords"], "risk_assessment": "Moderate leak impact.", "summary": "Account compromised in breaches."},
        "policy": {"policy_title": "Mitigation Policy", "full_policy_text": "Mitigation steps text details..."},
        "training": {"summary": "Routine quarterly training recommended.", "modules": []},
        "incident": {"security_score": 42, "score_rating": "CRITICAL", "summary": "No current IR plan established."}
    }
    
    print("Simulating PDF report generation...")
    out = generate_report(test_info, test_results, "outputs/reports/test_security_report.pdf")
    print(f"Test PDF saved to: {out}")

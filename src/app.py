"""
app.py — Gradio user interface for AI Cybersecurity Guardian.

Provides a responsive dark-themed dashboard with animated steps, audio capture,
visual scoring widgets, and custom download options.
"""

import os
import sys
import time
import gradio as gr
from dotenv import load_dotenv

# Path resolving for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from main import run_full_pipeline
from agents.vulnerability_scanner import scan_vulnerabilities
from agents.password_analyzer import analyze_passwords
from agents.phishing_detector import detect_phishing
from agents.breach_checker import check_breaches
from agents.policy_writer import write_security_policy
from agents.training_agent import create_training_plan
from agents.incident_planner import plan_incident_response
from voice.voice_input import transcribe_audio
from voice.voice_output import speak_response
from utils.pdf_generator import generate_report

# Load configuration
load_dotenv()

# HTML template builders for the custom stepper modal
def get_stepper_html(step_number: int, status_text: str = "") -> str:
    """Generates the HTML overlay for the liquid-glass loading stepper popup."""
    if step_number == 0:
        return '<div class="hidden-modal"></div>'
        
    steps_data = [
        ("1", "Vulnerability Scanner"),
        ("2", "Password Analyzer"),
        ("3", "Phishing Detector"),
        ("4", "Breach Checker"),
        ("5", "Policy Writer"),
        ("6", "Training Agent"),
        ("7", "Incident Planner")
    ]
    
    steps_html = ""
    for num, name in steps_data:
        step_idx = int(num)
        css_class = ""
        if step_idx < step_number:
            css_class = "completed"
        elif step_idx == step_number:
            css_class = "active"
            
        steps_html += f"""
        <div class="step-item {css_class}">
            <div class="step-num">{num}</div>
            <div class="step-label">{name}</div>
        </div>
        """
        
    return f"""
    <div class="modal-overlay">
        <div class="glass-card loading-card">
            <div class="radar-container">
                <div class="radar-sweep"></div>
                <div class="radar-crosshair-h"></div>
                <div class="radar-crosshair-v"></div>
                <div class="radar-blip-1"></div>
                <div class="radar-blip-2"></div>
                <div class="radar-blip-3"></div>
                <div class="radar-center"></div>
            </div>
            <h2 class="stepper-title">🔒 SECURING TARGET ENVIRONMENT</h2>
            <p class="stepper-subtitle">{status_text or 'Engaging intelligent scanning subagents...'}</p>
            <div class="stepper-progress">
                {steps_html}
            </div>
        </div>
    </div>
    """

def get_gauge_html(score: int, rating: str) -> str:
    """Generates an animated circular SVG gauge showing the security posture score."""
    # Stroke calculations for SVG circular progress (r=40, circum=251.2)
    circumference = 251.2
    dashoffset = circumference - (score / 100.0) * circumference
    
    # Define colors matching the ratings
    rating = rating.upper()
    if "SECURE" in rating:
        color = "#a78bfa"  # Purple
    elif "MODERATE" in rating:
        color = "#60a5fa"  # Blue
    elif "HIGH" in rating:
        color = "#ff8c00"  # Orange
    else:
        color = "#ff3e3e"  # Red
        
    return f"""
    <div class="gauge-wrapper">
        <svg class="gauge-svg" viewBox="0 0 100 100">
            <circle class="gauge-bg" cx="50" cy="50" r="40"></circle>
            <circle class="gauge-fill" cx="50" cy="50" r="40" 
                    style="stroke-dasharray: {circumference}; stroke-dashoffset: {dashoffset}; stroke: {color};">
            </circle>
            <text class="gauge-value" x="50" y="52" fill="{color}">{score}</text>
            <text class="gauge-label" x="50" y="68">/ 100</text>
        </svg>
        <div class="gauge-rating-box" style="border-color: {color}; text-shadow: 0 0 10px {color}; color: {color};">
            🛡️ {rating}
        </div>
    </div>
    """

# Custom CSS Styling
css_code = """
@import url('https://fonts.googleapis.com/css2?family=Fira+Code:wght@400;700&family=Inter:wght@300;400;600;700&display=swap');

body, gradio-app, .gradio-container {
    background-color: #06050c !important;
    background-image: 
        radial-gradient(at 0% 0%, rgba(139, 92, 246, 0.08) 0px, transparent 55%),
        radial-gradient(at 100% 100%, rgba(59, 130, 246, 0.08) 0px, transparent 55%),
        linear-gradient(to right, rgba(255, 255, 255, 0.005) 1px, transparent 1px),
        linear-gradient(to bottom, rgba(255, 255, 255, 0.005) 1px, transparent 1px) !important;
    background-size: 100% 100%, 100% 100%, 40px 40px, 40px 40px !important;
    font-family: 'Inter', sans-serif !important;
    color: #e2e8f0 !important;
}

/* Typography styles */
h1, h2, h3, h4, .stepper-title {
    font-family: 'Fira Code', monospace !important;
    font-weight: 700 !important;
    letter-spacing: -0.5px;
}

/* Glassmorphism Containers - Material M3 */
.glass-panel, .gradio-container .gr-box, .gradio-container .gr-panel, .gradio-container .gr-form {
    background: rgba(13, 10, 25, 0.55) !important;
    backdrop-filter: blur(24px) saturate(170%) !important;
    -webkit-backdrop-filter: blur(24px) saturate(170%) !important;
    border: 1px solid rgba(139, 92, 246, 0.15) !important;
    border-radius: 20px !important;
    box-shadow: 
        0 12px 40px 0 rgba(0, 0, 0, 0.6), 
        inset 0 1px 0 0 rgba(255, 255, 255, 0.08) !important;
    padding: 20px;
    position: relative;
    overflow: hidden;
}

/* Moving sheen effect */
.glass-panel::before {
    content: '';
    position: absolute;
    top: 0;
    left: -150%;
    width: 50%;
    height: 100%;
    background: linear-gradient(
        to right,
        rgba(255, 255, 255, 0) 0%,
        rgba(255, 255, 255, 0.04) 50%,
        rgba(255, 255, 255, 0) 100%
    );
    transform: skewX(-25deg);
    animation: shine 10s infinite linear;
    pointer-events: none;
}
@keyframes shine {
    0% { left: -150%; }
    50% { left: 150%; }
    100% { left: 150%; }
}

/* Header design */
.header-container {
    text-align: center;
    padding: 30px 10px;
    margin-bottom: 20px;
}
.header-shield {
    font-size: 3.5rem;
    display: inline-block;
    filter: drop-shadow(0 0 15px rgba(139, 92, 246, 0.7));
    animation: pulse 2s infinite ease-in-out;
}
@keyframes pulse {
    0% { transform: scale(1); filter: drop-shadow(0 0 10px rgba(139, 92, 246, 0.4)); }
    50% { transform: scale(1.08); filter: drop-shadow(0 0 25px rgba(139, 92, 246, 0.8)); }
    100% { transform: scale(1); filter: drop-shadow(0 0 10px rgba(139, 92, 246, 0.4)); }
}

/* Input Fields & Textareas override */
.gradio-container input[type="text"], 
.gradio-container input[type="number"], 
.gradio-container textarea,
.gradio-container select {
    background: rgba(18, 14, 35, 0.75) !important;
    border: 1px solid rgba(139, 92, 246, 0.2) !important;
    border-radius: 12px !important;
    color: #f8fafc !important;
    font-family: 'Inter', sans-serif !important;
    box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.2) !important;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}
.gradio-container input:focus, .gradio-container textarea:focus {
    border-color: #8b5cf6 !important;
    box-shadow: 0 0 0 2px rgba(139, 92, 246, 0.25), inset 0 2px 4px rgba(0, 0, 0, 0.2) !important;
}

/* Buttons style */
.btn-primary {
    background: linear-gradient(135deg, #8b5cf6 0%, #3b82f6 100%) !important;
    color: white !important;
    font-weight: 700 !important;
    border: none !important;
    border-radius: 14px !important;
    padding: 12px 24px !important;
    box-shadow: 0 4px 15px rgba(139, 92, 246, 0.3) !important;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    font-family: 'Fira Code', monospace !important;
    letter-spacing: 0.5px;
}
.btn-primary:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 25px rgba(139, 92, 246, 0.5), 0 4px 15px rgba(59, 130, 246, 0.3) !important;
}
.btn-secondary {
    background: rgba(139, 92, 246, 0.08) !important;
    border: 1px solid rgba(139, 92, 246, 0.2) !important;
    color: #e2e8f0 !important;
    font-weight: 600 !important;
    border-radius: 12px !important;
    transition: all 0.3s ease;
}
.btn-secondary:hover {
    background: rgba(139, 92, 246, 0.15) !important;
    border-color: rgba(139, 92, 246, 0.3) !important;
}

/* Modal Overlay & Stepper */
.modal-overlay {
    position: fixed;
    top: 0;
    left: 0;
    width: 100vw;
    height: 100vh;
    background: rgba(4, 3, 10, 0.75);
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    display: flex;
    justify-content: center;
    align-items: center;
    z-index: 9999;
    animation: fadeIn 0.4s ease forwards;
}
.loading-card {
    width: 90%;
    max-width: 600px;
    padding: 40px;
    text-align: center;
    background: rgba(13, 10, 25, 0.85) !important;
    border-color: rgba(139, 92, 246, 0.25) !important;
    box-shadow: 0 0 50px rgba(139, 92, 246, 0.15) !important;
}
.hidden-modal {
    display: none !important;
}

/* Hacker panel radar animation and assets (Blue/Purple) */
.radar-container {
    width: 260px;
    height: 260px;
    margin: 30px auto;
    border-radius: 50%;
    border: 1px solid rgba(139, 92, 246, 0.25);
    background: radial-gradient(circle, rgba(20, 15, 45, 0.6) 0%, rgba(6, 4, 15, 0.95) 100%);
    position: relative;
    box-shadow: 0 0 40px rgba(139, 92, 246, 0.15), inset 0 0 30px rgba(139, 92, 246, 0.1);
    overflow: hidden;
}

/* Radar grid rings */
.radar-container::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0; bottom: 0;
    border-radius: 50%;
    background: 
        radial-gradient(circle at center, transparent 30%, rgba(139, 92, 246, 0.08) 30.5%, rgba(139, 92, 246, 0.08) 31%, transparent 31.5%),
        radial-gradient(circle at center, transparent 55%, rgba(139, 92, 246, 0.08) 55.5%, rgba(139, 92, 246, 0.08) 56%, transparent 56.5%),
        radial-gradient(circle at center, transparent 80%, rgba(139, 92, 246, 0.08) 80.5%, rgba(139, 92, 246, 0.08) 81%, transparent 81.5%);
    pointer-events: none;
}

/* Radar Crosshairs */
.radar-crosshair-h {
    position: absolute;
    top: 50%; left: 5%; right: 5%;
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(139, 92, 246, 0.3) 20%, rgba(139, 92, 246, 0.3) 80%, transparent);
}
.radar-crosshair-v {
    position: absolute;
    left: 50%; top: 5%; bottom: 5%;
    width: 1px;
    background: linear-gradient(180deg, transparent, rgba(139, 92, 246, 0.3) 20%, rgba(139, 92, 246, 0.3) 80%, transparent);
}

.radar-sweep {
    position: absolute;
    width: 100%;
    height: 100%;
    background: conic-gradient(from 0deg, rgba(139, 92, 246, 0.4) 0deg, rgba(59, 130, 246, 0.1) 120deg, transparent 270deg, transparent 360deg);
    border-radius: 50%;
    animation: sweep 3s infinite linear;
    transform-origin: center;
}

/* Radar Center target lock marker */
.radar-center {
    position: absolute;
    width: 12px;
    height: 12px;
    background: transparent;
    border: 2px solid #8b5cf6;
    border-radius: 50%;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    box-shadow: 0 0 12px #8b5cf6;
    animation: beacon 1.5s infinite ease-in-out;
}
.radar-center::after {
    content: '';
    position: absolute;
    width: 4px;
    height: 4px;
    background: #3b82f6;
    border-radius: 50%;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
}

/* Blips/Targets detected during scan */
.radar-blip-1 {
    position: absolute;
    top: 30%;
    left: 65%;
    width: 6px;
    height: 6px;
    background: #ec4899;
    border-radius: 50%;
    box-shadow: 0 0 10px #ec4899;
    animation: blink-blip 2s infinite ease-in-out;
    animation-delay: 0.3s;
}

.radar-blip-2 {
    position: absolute;
    top: 70%;
    left: 25%;
    width: 5px;
    height: 5px;
    background: #3b82f6;
    border-radius: 50%;
    box-shadow: 0 0 8px #3b82f6;
    animation: blink-blip 1.8s infinite ease-in-out;
    animation-delay: 0.9s;
}

.radar-blip-3 {
    position: absolute;
    top: 45%;
    left: 40%;
    width: 5px;
    height: 5px;
    background: #a78bfa;
    border-radius: 50%;
    box-shadow: 0 0 8px #a78bfa;
    animation: blink-blip 2.5s infinite ease-in-out;
    animation-delay: 1.4s;
}

@keyframes sweep {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
}
@keyframes beacon {
    0% { transform: translate(-50%, -50%) scale(0.9); opacity: 0.6; }
    50% { transform: translate(-50%, -50%) scale(1.3); opacity: 1; }
    100% { transform: translate(-50%, -50%) scale(0.9); opacity: 0.6; }
}
@keyframes blink-blip {
    0%, 100% { opacity: 0.1; transform: scale(0.8); }
    50% { opacity: 1; transform: scale(1.2); }
}

.stepper-title {
    color: #a78bfa;
    font-size: 1.4rem;
    margin-bottom: 5px;
    text-shadow: 0 0 10px rgba(139, 92, 246, 0.4);
}
.stepper-subtitle {
    color: #94a3b8;
    margin-bottom: 30px;
}

/* Stepper items */
.stepper-progress {
    display: flex;
    flex-direction: column;
    gap: 12px;
    text-align: left;
    max-width: 400px;
    margin: 0 auto;
}
.step-item {
    display: flex;
    align-items: center;
    gap: 15px;
    opacity: 0.35;
    transition: all 0.3s ease;
}
.step-item.active {
    opacity: 1;
    transform: scale(1.03);
}
.step-item.completed {
    opacity: 0.8;
}
.step-num {
    width: 28px;
    height: 28px;
    border-radius: 50%;
    border: 2px solid #64748b;
    display: flex;
    align-items: center;
    justify-content: center;
    font-family: 'Fira Code', monospace;
    font-weight: 700;
    transition: all 0.3s ease;
}
.step-item.active .step-num {
    border-color: #a78bfa;
    background: rgba(139, 92, 246, 0.15);
    color: #a78bfa;
    box-shadow: 0 0 12px rgba(139, 92, 246, 0.4);
    animation: flash 1.5s infinite alternate;
}
.step-item.completed .step-num {
    border-color: #3b82f6;
    background: #3b82f6;
    color: #ffffff;
}
.step-label {
    font-size: 0.95rem;
    font-weight: 500;
}
.step-item.active .step-label {
    color: #a78bfa;
}
.step-item.completed .step-label {
    color: #e2e8f0;
}
@keyframes flash {
    0% { box-shadow: 0 0 2px rgba(139, 92, 246, 0.2); }
    100% { box-shadow: 0 0 15px rgba(139, 92, 246, 0.6); }
}

/* Animated Gauge Design */
.gauge-wrapper {
    display: flex;
    flex-direction: column;
    align-items: center;
    margin-bottom: 25px;
}
.gauge-svg {
    width: 200px;
    height: 200px;
}
.gauge-bg {
    fill: none;
    stroke: rgba(255, 255, 255, 0.05);
    stroke-width: 8;
}
.gauge-fill {
    fill: none;
    stroke-width: 8;
    stroke-linecap: round;
    transform: rotate(-90deg);
    transform-origin: 50% 50%;
    transition: stroke-dashoffset 2s cubic-bezier(0.1, 0.8, 0.2, 1);
}
.gauge-value {
    font-family: 'Fira Code', monospace;
    font-size: 20px;
    font-weight: 700;
    text-anchor: middle;
}
.gauge-label {
    font-family: 'Inter', sans-serif;
    font-size: 8px;
    fill: #64748b;
    text-anchor: middle;
}
.gauge-rating-box {
    margin-top: -15px;
    padding: 6px 16px;
    border-radius: 20px;
    border: 1.5px solid;
    font-family: 'Fira Code', monospace;
    font-size: 0.9rem;
    font-weight: 700;
    background: rgba(10, 14, 20, 0.6);
}

/* Accordions styling overrides */
.gradio-container .gr-accordion {
    margin-bottom: 10px !important;
    background: rgba(15, 23, 42, 0.25) !important;
    border: 1px solid rgba(255, 255, 255, 0.06) !important;
}
.gradio-container .gr-accordion-header {
    font-family: 'Fira Code', monospace !important;
    font-weight: 600 !important;
    font-size: 1rem !important;
    color: #f1f5f9 !important;
}

/* Hide Audio Player controls from visual dashboard but keep functionality */
.hidden-audio-player {
    display: none !important;
}

/* Animations classes */
.fade-in-slide {
    animation: fadeInSlide 0.8s ease forwards;
}
@keyframes fadeInSlide {
    0% { opacity: 0; transform: translateY(20px); }
    100% { opacity: 1; transform: translateY(0); }
}
@keyframes fadeIn {
    0% { opacity: 0; }
    100% { opacity: 1; }
}
"""

def process_voice_notes(audio_path: str) -> str:
    """Invokes the audio transcriber and handles errors."""
    if not audio_path:
        return ""
    transcription = transcribe_audio(audio_path, language="en")
    return transcription

def run_app_pipeline(
    business_name,
    system_type,
    software_used,
    network_type,
    employee_count,
    data_stored,
    email,
    voice_notes
):
    """
    Generator pipeline runner yielding live step-by-step UI loading changes
    before outputting the final compilation.
    """
    system_info = {
        "business_name": business_name,
        "system_type": system_type,
        "software_used": f"{software_used}. Voice Notes: {voice_notes}" if voice_notes else software_used,
        "network_type": network_type,
        "employee_count": employee_count,
        "data_stored": data_stored
    }

    # Yield step 1 loader
    yield (
        get_stepper_html(1, "Scanning network profiles and auditing application endpoints..."),
        gr.update(visible=False),
        gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), gr.update(),
        gr.update(value=None), gr.update(value=None)
    )
    time.sleep(1.2)
    
    # 1. Run independent analysis agents
    results = {}
    
    # Vulnerability Scanner
    try:
        results["vulnerability"] = scan_vulnerabilities(system_info)
    except Exception as e:
        results["vulnerability"] = {"vulnerabilities": [], "critical_count": 0, "high_count": 0, "outdated_software_count": 0, "summary": f"Scanner failed: {e}"}

    # Yield step 2 loader
    yield (
        get_stepper_html(2, "Verifying credential controls and auditing password policies..."),
        gr.update(visible=False),
        gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), gr.update(),
        gr.update(), gr.update()
    )
    time.sleep(1.0)

    # Password Analyzer
    try:
        results["password"] = analyze_passwords(system_info)
    except Exception as e:
        results["password"] = {"has_password_policy": False, "two_factor_enabled": False, "weaknesses": [], "risk_level": "high", "recommendations": [], "summary": f"Analyzer failed: {e}"}

    # Yield step 3 loader
    yield (
        get_stepper_html(3, "Assessing social engineering profiles and calculating email phishing risks..."),
        gr.update(visible=False),
        gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), gr.update(),
        gr.update(), gr.update()
    )
    time.sleep(1.0)

    # Phishing Detector
    try:
        results["phishing"] = detect_phishing(system_info)
    except Exception as e:
        results["phishing"] = {"phishing_risk_level": "medium", "risk_factors": [], "recommendations": [], "summary": f"Detector failed: {e}"}

    # Yield step 4 loader
    yield (
        get_stepper_html(4, "Searching public database breach repositories for active credential leaks..."),
        gr.update(visible=False),
        gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), gr.update(),
        gr.update(), gr.update()
    )
    time.sleep(1.0)

    # Breach Checker
    try:
        results["breach"] = check_breaches(email, system_info)
    except Exception as e:
        results["breach"] = {"breached": False, "breach_count": 0, "breach_names": [], "data_exposed_types": [], "risk_assessment": "Failure.", "summary": f"Breach agent failed: {e}"}

    # Yield step 5 loader
    yield (
        get_stepper_html(5, "Compiling security compliance criteria and writing mitigation policies..."),
        gr.update(visible=False),
        gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), gr.update(),
        gr.update(), gr.update()
    )
    time.sleep(1.0)

    # Policy Writer
    try:
        results["policy"] = write_security_policy(
            system_info,
            results["vulnerability"],
            results["password"],
            results["phishing"],
            results["breach"]
        )
    except Exception as e:
        results["policy"] = {"policy_title": "Emergency Policy Outline", "policy_sections": [], "full_policy_text": f"Writer failed: {e}"}

    # Yield step 6 loader
    yield (
        get_stepper_html(6, "Drafting employee awareness objectives and training timelines..."),
        gr.update(visible=False),
        gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), gr.update(),
        gr.update(), gr.update()
    )
    time.sleep(1.0)

    # Training Planner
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
        results["training"] = {"modules": [], "total_modules": 0, "summary": f"Training advisor failed: {e}"}

    # Yield step 7 loader
    yield (
        get_stepper_html(7, "Designing incident containment playbooks and finalizing crisis escalation channels..."),
        gr.update(visible=False),
        gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), gr.update(),
        gr.update(), gr.update()
    )
    time.sleep(1.2)

    # Incident Planner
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
        results["incident"] = {
            "incident_response_plan": {"immediate_steps": [], "escalation_path": [], "emergency_contacts_template": []},
            "security_score": 0, "score_rating": "CRITICAL", "score_breakdown": [], "summary": f"Incident planner failed: {e}"
        }

    # Final PDF Generation
    pdf_path = "outputs/reports/security_report.pdf"
    try:
        generate_report(system_info, results, pdf_path)
    except Exception as e:
        print(f"Error compiling PDF: {e}")
        pdf_path = None

    # Retrieve score parameters
    score = results["incident"]["security_score"]
    rating = results["incident"]["score_rating"]

    # Build detailed formatting for UI Accordions
    # Vulnerability List
    vuln_out = f"**Executive Summary:** {results['vulnerability']['summary']}\n\n"
    if results["vulnerability"]["vulnerabilities"]:
        vuln_out += "### Detected System Risks\n"
        for v in results["vulnerability"]["vulnerabilities"]:
            vuln_out += f"💥 **{v['name']}** ({v['severity'].upper()})\n"
            vuln_out += f"📄 *Description:* {v['description']}\n"
            vuln_out += f"🛠️ *Mitigation:* {v['recommendation']}\n\n"
    else:
        vuln_out += "✅ No major outdated systems or endpoint vulnerabilities identified."

    # Identity Policy
    pass_out = f"**Executive Summary:** {results['password']['summary']}\n\n"
    pass_out += f"🔑 **Password Policy Enforced:** {results['password']['has_password_policy']}\n"
    pass_out += f"🛡️ **Multi-Factor Auth (2FA):** {results['password']['two_factor_enabled']}\n"
    pass_out += f"⚠️ **Risk Level Assessment:** {results['password']['risk_level'].upper()}\n\n"
    if results["password"]["weaknesses"]:
        pass_out += "### Identity Weaknesses Found\n"
        for w in results["password"]["weaknesses"]:
            pass_out += f"- {w}\n"
        pass_out += "\n"
    if results["password"]["recommendations"]:
        pass_out += "### Identity Recommendations\n"
        for r in results["password"]["recommendations"]:
            pass_out += f"- {r}\n"

    # Phishing
    phish_out = f"**Executive Summary:** {results['phishing']['summary']}\n\n"
    phish_out += f"🎣 **Phishing Risk Susceptibility:** {results['phishing']['phishing_risk_level'].upper()}\n\n"
    if results["phishing"]["risk_factors"]:
        phish_out += "### Human Factor Risk Elements\n"
        for f in results["phishing"]["risk_factors"]:
            phish_out += f"- {f}\n"
        phish_out += "\n"
    if results["phishing"]["recommendations"]:
        phish_out += "### Training Recommendations\n"
        for r in results["phishing"]["recommendations"]:
            phish_out += f"- {r}\n"

    # Breach Checks
    breach_out = f"**Database Compromise Scan Results:** {results['breach']['summary']}\n\n"
    breach_out += f"🚨 **Exposed Email:** {email}\n"
    breach_out += f"📂 **Active Breach Incidents:** {results['breach']['breach_count']}\n"
    if results["breach"]["breach_names"]:
        breach_out += f"🔍 **Breached Data Sources:** {', '.join(results['breach']['breach_names'])}\n"
    if results["breach"]["data_exposed_types"]:
        breach_out += f"⚠️ **Leaked Data Types:** {', '.join(results['breach']['data_exposed_types'])}\n"
    breach_out += f"\n### Threat Assessment\n{results['breach']['risk_assessment']}"

    # Custom Policy Drafts
    policy_out = f"# {results['policy']['policy_title']}\n\n"
    if results["policy"]["policy_sections"]:
        for section in results["policy"]["policy_sections"]:
            policy_out += f"## {section['heading']}\n{section['content']}\n\n"
    else:
        policy_out += results["policy"]["full_policy_text"]

    # Training Roadmap
    train_out = f"**rollout Strategy:** {results['training']['summary']}\n\n"
    if results["training"]["modules"]:
        train_out += "### Scheduled Training Curriculums\n"
        for mod in results["training"]["modules"]:
            train_out += f"🎓 **{mod['title']}** ({mod['duration_minutes']} minutes)\n"
            train_out += f"📝 *Goal:* {mod['description']}\n"
            train_out += f"📚 *Topics:* {', '.join(mod['topics'])}\n\n"

    # Incident Containment Playbook
    inc_plan = results["incident"]["incident_response_plan"]
    inc_out = f"**Preparedness Statement:** {results['incident']['summary']}\n\n"
    inc_out += "### 🏃 Immediate Response Steps\n"
    for step in inc_plan.get("immediate_steps", []):
        inc_out += f"1. **{step}**\n"
    inc_out += "\n### 📈 Emergency Escalation Channels\n"
    for esc in inc_plan.get("escalation_path", []):
        inc_out += f"- {esc}\n"
    inc_out += "\n### ☎️ Critical Contacts Roster\n"
    for contact in inc_plan.get("emergency_contacts_template", []):
        inc_out += f"- {contact}\n"

    # Compile score calculation points list
    breakdown_text = "### Calculated Posture Score Breakdown:\n"
    for rule in results["incident"]["score_breakdown"]:
        points_str = f"+{rule['points']}" if rule['points'] > 0 else f"{rule['points']}"
        breakdown_text += f"- {rule['reason']}: `{points_str}` pts\n"

    summary_spoken_text = (
        f"Security scan complete. The security score is {score} out of 100, which indicates a {rating} status. "
        f"Critical immediate action is recommended for your containment playbook. Please review the generated PDF report."
    )

    # Yield final results card and hide loader
    yield (
        get_stepper_html(0),  # Close modal
        gr.update(visible=True),  # Show results panel
        gr.update(value=score_data_state_binder(score, rating, breakdown_text)), # SVG Gauge
        gr.update(value=vuln_out), # Acc 1
        gr.update(value=pass_out), # Acc 2
        gr.update(value=phish_out), # Acc 3
        gr.update(value=breach_out), # Acc 4
        gr.update(value=policy_out), # Acc 5
        gr.update(value=train_out), # Acc 6
        gr.update(value=inc_out), # Acc 7
        pdf_path, # File Downloader
        summary_spoken_text # Text storage for gTTS
    )

def score_data_state_binder(score, rating, breakdown_md):
    """Combines SVG Gauge and breakdown notes for display."""
    return f"""
    <div style="display: flex; flex-direction: column; align-items: center;">
        {get_gauge_html(score, rating)}
        <div style="margin-top: 15px; width: 100%; max-width: 500px; padding: 15px; background: rgba(255,255,255,0.02); border-radius: 8px; font-size: 0.9rem; border: 1px solid rgba(255,255,255,0.05);">
            {breakdown_md}
        </div>
    </div>
    """

def audio_summary_narrator(spoken_text):
    """Triggers speak_response gTTS rendering."""
    if not spoken_text:
        return None
    file_path = speak_response(spoken_text, language="en")
    return file_path

# Gradio Interface Setup
with gr.Blocks(title="AI Cybersecurity Guardian") as demo:
    
    # Hidden controls
    stepper_state = gr.HTML(value=get_stepper_html(0))
    spoken_summary_holder = gr.State(value="")
    
    # ── Header Section ──
    with gr.Row(elem_classes=["header-container"]):
        with gr.Column():
            gr.HTML("""
                <div class="header-shield">🛡️</div>
                <h1 style="font-size: 2.2rem; margin-top: 10px; color: #00ff9d; text-shadow: 0 0 15px rgba(0, 255, 157, 0.4);">
                    AI CYBERSECURITY GUARDIAN
                </h1>
                <p style="color: #94a3b8; font-size: 1.1rem; font-weight: 300;">
                    Autonomous risk scanning, custom security policies, and incident mitigation playbooks.
                </p>
            """)

    # ── Main Content Grid ──
    with gr.Row():
        
        # Left Panel: Questionnaire Input Form
        with gr.Column(scale=1, elem_classes=["glass-panel"]):
            gr.HTML("<h3 style='color: #00ff9d; border-bottom: 1px solid rgba(255,255,255,0.1); padding-bottom: 8px; margin-bottom: 15px;'>📝 Company Security Profile</h3>")
            
            biz_name = gr.Textbox(label="Business Name", placeholder="e.g. Initech Corp", value="Initech Corp")
            email = gr.Textbox(label="Verification Email (Breach Auditing)", placeholder="e.g. admin@initech.com", value="admin@initech.com")
            
            with gr.Row():
                sys_type = gr.Dropdown(
                    label="Infrastructure Deployment", 
                    choices=["Cloud-native (AWS/GCP/Azure)", "On-premises Active Directory", "Hybrid Workstation / VPN", "Local Endpoints Only"], 
                    value="Cloud-native (AWS/GCP/Azure)"
                )
                emp_count = gr.Slider(label="Total Workforce Size", minimum=1, maximum=5000, step=5, value=45)
                
            software_list = gr.Textbox(
                label="Software Stack", 
                placeholder="e.g. Office 365, AWS ECS, Jira, Slack, outdated Docker v18", 
                value="Office 365, AWS ECS, Jira, Slack, outdated Docker v18"
            )
            net_type = gr.Dropdown(
                label="Primary Network Environment", 
                choices=["Protected Enterprise Wi-Fi", "Remote/Home Wi-Fi (unprotected)", "Public/Shared Wi-Fi Network", "Segmented Corporate VLAN"], 
                value="Remote/Home Wi-Fi (unprotected)"
            )
            data_types = gr.Textbox(
                label="Stored Assets & Records", 
                placeholder="e.g. Customer credit card numbers (unencrypted SQL DB), health data, code source repositories", 
                value="Customer credit card numbers (unencrypted SQL DB), code source repositories"
            )

            # Audio Input Section
            gr.HTML("<h4 style='color: #06b6d4; margin-top: 15px;'>🎙️ Supplementary Voice Profile Notes</h4>")
            mic_input = gr.Audio(sources=["microphone"], type="filepath", label="Record Audio Notes (Spoken descriptions of systems, vulnerabilities, etc.)")
            voice_transcript = gr.Textbox(label="Transcribed Voice Details", placeholder="Transcribed text will appear here...", interactive=True)
            
            # Action Button
            analyze_btn = gr.Button("🛡️ RUN CYBERSECURITY AUDIT", elem_classes=["btn-primary"])

        # Right Panel: Results Dashboard
        with gr.Column(scale=1, visible=False) as results_panel:
            with gr.Column(elem_classes=["glass-panel"]):
                gr.HTML("<h3 style='color: #00ff9d; border-bottom: 1px solid rgba(255,255,255,0.1); padding-bottom: 8px; margin-bottom: 15px;'>📊 Audit Dashboard</h3>")
                
                # Gauge SVG slot
                gauge_state = gr.HTML()
                
                # Audio narration playback slot
                audio_play = gr.Audio(label="Audio Summary Narrator", elem_classes=["hidden-audio-player"])
                
                # Control Buttons Row
                with gr.Row():
                    narrate_btn = gr.Button("🔊 HEAR EXECUTIVE SUMMARY", elem_classes=["btn-secondary"])
                    pdf_download = gr.File(label="📄 Download Custom Security PDF Report")
                    
                gr.HTML("<h4 style='color: #00ff9d; margin-top: 25px;'>🔍 Audit Breakdown Details</h4>")
                
                # Accordions
                with gr.Accordion("🛡️ 1. Infrastructure Vulnerabilities", open=False) as acc_vuln:
                    vuln_view = gr.Markdown()
                with gr.Accordion("🔑 2. Credential & Password Control Policies", open=False) as acc_pass:
                    pass_view = gr.Markdown()
                with gr.Accordion("🎣 3. Human Factor Phishing Exposures", open=False) as acc_phish:
                    phish_view = gr.Markdown()
                with gr.Accordion("🛑 4. Public Leak & Breach History", open=False) as acc_breach:
                    breach_view = gr.Markdown()
                with gr.Accordion("📜 5. Custom Security Policy Guidelines", open=False) as acc_policy:
                    policy_view = gr.Markdown()
                with gr.Accordion("🎓 6. Employee Training Curriculum", open=False) as acc_train:
                    train_view = gr.Markdown()
                with gr.Accordion("🚨 7. Incident Containment & Escalation Playbook", open=False) as acc_incident:
                    incident_view = gr.Markdown()

    # ── Interactive Event Bindings ──
    # Audio transcript mapping
    mic_input.change(
        fn=process_voice_notes,
        inputs=[mic_input],
        outputs=[voice_transcript]
    )

    # Core submission workflow mapping
    analyze_btn.click(
        fn=run_app_pipeline,
        inputs=[
            biz_name,
            sys_type,
            software_list,
            net_type,
            emp_count,
            data_types,
            email,
            voice_transcript
        ],
        outputs=[
            stepper_state,          # Step loading popup controller
            results_panel,          # Visible results trigger
            gauge_state,            # Visual SVG gauge markup
            vuln_view,              # Acc 1 text
            pass_view,              # Acc 2 text
            phish_view,             # Acc 3 text
            breach_view,            # Acc 4 text
            policy_view,            # Acc 5 text
            train_view,             # Acc 6 text
            incident_view,          # Acc 7 text
            pdf_download,           # PDF File download widget
            spoken_summary_holder   # Secret spoken summary string holder
        ]
    )

    # Narrator player action triggers
    narrate_btn.click(
        fn=audio_summary_narrator,
        inputs=[spoken_summary_holder],
        outputs=[audio_play]
    ).then(
        # Trigger play action after audio file updates
        fn=None,
        js="() => { setTimeout(() => { const aud = document.querySelector('audio'); if(aud) { aud.play(); } }, 500); }"
    )

if __name__ == "__main__":
    demo.queue()
    demo.launch(server_name="127.0.0.1", css=css_code, share=False)

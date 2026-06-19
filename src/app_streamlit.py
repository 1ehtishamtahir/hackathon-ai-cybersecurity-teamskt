"""
app_streamlit.py — Streamlit user interface for AI Cybersecurity Guardian.

Provides a responsive dark-themed dashboard with animated steps, audio capture,
visual scoring widgets, and custom download options.
"""

import os
import sys
import time
import tempfile
import streamlit as st
from dotenv import load_dotenv

# Ensure correct path resolution for imports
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

# Page configuration
st.set_page_config(
    page_title="AI Cybersecurity Guardian",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS matching the Gradio "Liquid Glass" and Cyberpunk visual theme
cyber_css = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fira+Code:wght@400;700&family=Inter:wght@300;400;600;700&display=swap');

/* Main application background and layout adjustments with blue/purple gradients */
.stApp {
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

/* Typography headers with electric blue and purple theme */
h1, h2, h3, h4, .cyber-header {
    font-family: 'Fira Code', monospace !important;
    font-weight: 700 !important;
    letter-spacing: -0.5px;
    color: #a78bfa !important;
    text-shadow: 0 0 15px rgba(139, 92, 246, 0.4);
}

/* Material M3 Glassmorphism Panels */
.glass-panel {
    background: rgba(13, 10, 25, 0.55) !important;
    backdrop-filter: blur(24px) saturate(170%) !important;
    -webkit-backdrop-filter: blur(24px) saturate(170%) !important;
    border: 1px solid rgba(139, 92, 246, 0.15) !important;
    border-radius: 20px !important;
    box-shadow: 
        0 12px 40px 0 rgba(0, 0, 0, 0.6), 
        inset 0 1px 0 0 rgba(255, 255, 255, 0.08) !important;
    padding: 24px;
    margin-bottom: 20px;
    position: relative;
    overflow: hidden;
    transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.glass-panel:hover {
    box-shadow: 
        0 16px 48px 0 rgba(139, 92, 246, 0.08), 
        0 12px 40px 0 rgba(0, 0, 0, 0.6),
        inset 0 1px 0 0 rgba(255, 255, 255, 0.1) !important;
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

/* Animated Pulse Shield in purple */
.shield-pulse {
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

/* Form controls styling with Material-like layout */
div[data-baseweb="input"], div[data-baseweb="textarea"], select {
    background-color: rgba(18, 14, 35, 0.75) !important;
    border: 1px solid rgba(139, 92, 246, 0.2) !important;
    border-radius: 12px !important;
    color: #f8fafc !important;
    box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.2) !important;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
}

div[data-baseweb="input"]:focus-within, div[data-baseweb="textarea"]:focus-within {
    border-color: #8b5cf6 !important;
    box-shadow: 0 0 0 2px rgba(139, 92, 246, 0.25), inset 0 2px 4px rgba(0, 0, 0, 0.2) !important;
}

/* Material buttons styling override */
div.stButton > button {
    background: linear-gradient(135deg, #8b5cf6 0%, #3b82f6 100%) !important;
    color: white !important;
    font-weight: 700 !important;
    border: none !important;
    border-radius: 14px !important;
    padding: 12px 24px !important;
    font-family: 'Fira Code', monospace !important;
    box-shadow: 0 4px 15px rgba(139, 92, 246, 0.3) !important;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    letter-spacing: 0.5px;
}

div.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 25px rgba(139, 92, 246, 0.5), 0 4px 15px rgba(59, 130, 246, 0.3) !important;
    color: white !important;
}

div.stButton > button:active {
    transform: translateY(1px);
    box-shadow: 0 2px 8px rgba(139, 92, 246, 0.4) !important;
}

/* Styled Alert/Status boxes */
.cyber-alert {
    padding: 12px;
    border-radius: 10px;
    border-left: 4px solid #8b5cf6;
    background: rgba(139, 92, 246, 0.05);
    font-family: 'Fira Code', monospace;
    font-size: 0.9rem;
    margin-bottom: 10px;
}

/* Hacker panel radar animation and assets (Blue/Purple Theme) */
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

/* Progress Stepper layout with Material rounded timeline markers */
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
}
.step-item.active .step-num {
    border-color: #a78bfa;
    background: rgba(139, 92, 246, 0.15);
    color: #a78bfa;
    box-shadow: 0 0 12px rgba(139, 92, 246, 0.4);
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

/* SVG score gauge with blue/purple glow effects */
.gauge-wrapper {
    display: flex;
    flex-direction: column;
    align-items: center;
    margin: 20px 0;
}
.gauge-svg {
    width: 200px;
    height: 200px;
    filter: drop-shadow(0 0 15px rgba(139, 92, 246, 0.15));
}
.gauge-bg {
    fill: none;
    stroke: rgba(255, 255, 255, 0.04);
    stroke-width: 8;
}
.gauge-fill {
    fill: none;
    stroke-width: 8;
    stroke-linecap: round;
    transform: rotate(-90deg);
    transform-origin: 50% 50%;
    transition: stroke-dashoffset 1s ease-in-out;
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
    background: rgba(13, 10, 25, 0.85);
}
</style>
"""
st.markdown(cyber_css, unsafe_allow_html=True)

# Helper function to generate gauge SVG markup
def render_gauge_svg(score: int, rating: str) -> str:
    circumference = 251.2
    dashoffset = circumference - (score / 100.0) * circumference
    rating = rating.upper()
    
    if "SECURE" in rating:
        color = "#a78bfa"
    elif "MODERATE" in rating:
        color = "#60a5fa"
    elif "HIGH" in rating:
        color = "#ff8c00"
    else:
        color = "#ff3e3e"
        
    return f"""
    <div class="gauge-wrapper">
        <svg class="gauge-svg" viewBox="0 0 100 100">
            <circle class="gauge-bg" cx="50" cy="50" r="40"></circle>
            <circle class="gauge-fill" cx="50" cy="50" r="40" 
                    style="stroke-dasharray: {circumference}; stroke-dashoffset: {dashoffset}; stroke: {color};">
            </circle>
            <text class="gauge-value" cx="50" cy="50" x="50" y="52" fill="{color}">{score}</text>
            <text class="gauge-label" x="50" y="68">/ 100</text>
        </svg>
        <div class="gauge-rating-box" style="border-color: {color}; color: {color}; text-shadow: 0 0 10px {color};">
            🛡️ {rating}
        </div>
    </div>
    """

def run_streamlit_stepper_loader(status_index: int, msg: str):
    """Draws the simulated liquid glass loading panel."""
    steps = [
        ("1", "Vulnerability Scanner"),
        ("2", "Password Analyzer"),
        ("3", "Phishing Detector"),
        ("4", "Breach Checker"),
        ("5", "Policy Writer"),
        ("6", "Training Agent"),
        ("7", "Incident Planner")
    ]
    
    steps_html = ""
    for num, name in steps:
        step_idx = int(num)
        css_class = ""
        if step_idx < status_index:
            css_class = "completed"
        elif step_idx == status_index:
            css_class = "active"
            
        steps_html += f"""
        <div class="step-item {css_class}">
            <div class="step-num">{num}</div>
            <div class="step-label">{name}</div>
        </div>
        """
        
    loader_html = f"""
    <div class="glass-panel" style="text-align: center; max-width: 500px; margin: 20px auto;">
        <div class="radar-container">
            <div class="radar-sweep"></div>
            <div class="radar-crosshair-h"></div>
            <div class="radar-crosshair-v"></div>
            <div class="radar-blip-1"></div>
            <div class="radar-blip-2"></div>
            <div class="radar-blip-3"></div>
            <div class="radar-center"></div>
        </div>
        <h3 style="color: #00ff9d; font-size: 1.25rem; margin-bottom: 5px;">🔒 SECURING TARGET ENVIRONMENT</h3>
        <p style="color: #94a3b8; font-size: 0.9rem; margin-bottom: 25px;">{msg}</p>
        <div class="stepper-progress">
            {steps_html}
        </div>
    </div>
    """
    return loader_html

# Header Layout
st.markdown("""
<div style="text-align: center; padding: 20px 0;">
    <div class="shield-pulse">🛡️</div>
    <h1>AI CYBERSECURITY GUARDIAN</h1>
    <p style="color: #94a3b8; font-size: 1.1rem; font-weight: 300;">
        Autonomous risk scanning, custom security policies, and incident mitigation playbooks.
    </p>
</div>
""", unsafe_allow_html=True)

# Grid Layout: Left Input Panel, Right Results Panel
col_form, col_results = st.columns([1, 1], gap="large")

# Left Column Form
with col_form:
    st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
    st.subheader("📝 Company Security Profile")
    
    biz_name = st.text_input("Business Name", value="Initech Corp")
    email = st.text_input("Verification Email (Breach Auditing)", value="admin@initech.com")
    
    col_row_1, col_row_2 = st.columns(2)
    with col_row_1:
        sys_type = st.selectbox(
            "Infrastructure Deployment", 
            ["Cloud-native (AWS/GCP/Azure)", "On-premises Active Directory", "Hybrid Workstation / VPN", "Local Endpoints Only"]
        )
    with col_row_2:
        emp_count = st.number_input("Total Workforce Size", min_value=1, max_value=5000, value=45, step=5)
        
    software_list = st.text_area(
        "Software Stack", 
        value="Office 365, AWS ECS, Jira, Slack, outdated Docker v18"
    )
    net_type = st.selectbox(
        "Primary Network Environment", 
        ["Protected Enterprise Wi-Fi", "Remote/Home Wi-Fi (unprotected)", "Public/Shared Wi-Fi Network", "Segmented Corporate VLAN"]
    )
    data_types = st.text_area(
        "Stored Assets & Records", 
        value="Customer credit card numbers (unencrypted SQL DB), code source repositories"
    )

    # Audio recorder input
    st.markdown("#### 🎙️ Voice Profile Notes")
    audio_file = st.audio_input("Record audio notes to append details")
    
    voice_transcript = ""
    if audio_file is not None:
        with st.spinner("Transcribing audio notes..."):
            # Save streamlit uploaded audio temporarily
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_audio:
                temp_audio.write(audio_file.read())
                temp_path = temp_audio.name
            
            try:
                voice_transcript = transcribe_audio(temp_path, language="en")
                if voice_transcript:
                    st.info(f"Transcribed Notes: {voice_transcript}")
            except Exception as e:
                st.error(f"Transcription Error: {e}")
            finally:
                if os.path.exists(temp_path):
                    os.remove(temp_path)
                    
    analyze_submit = st.button("🛡️ RUN CYBERSECURITY AUDIT", use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

# Right Column Results (Conditional Rendering)
with col_results:
    if analyze_submit:
        # Initialise placeholder to draw progress steps
        progress_placeholder = st.empty()
        
        system_info = {
            "business_name": biz_name,
            "system_type": sys_type,
            "software_used": f"{software_list}. Voice Notes: {voice_transcript}" if voice_transcript else software_list,
            "network_type": net_type,
            "employee_count": emp_count,
            "data_stored": data_types
        }

        # Step 1
        progress_placeholder.markdown(run_streamlit_stepper_loader(1, "Scanning network profiles and auditing application endpoints..."), unsafe_allow_html=True)
        results = {}
        try:
            results["vulnerability"] = scan_vulnerabilities(system_info)
        except Exception as e:
            results["vulnerability"] = {"vulnerabilities": [], "critical_count": 0, "high_count": 0, "outdated_software_count": 0, "summary": f"Scanner failed: {e}"}
        time.sleep(1.0)
        
        # Step 2
        progress_placeholder.markdown(run_streamlit_stepper_loader(2, "Verifying credential controls and auditing password policies..."), unsafe_allow_html=True)
        try:
            results["password"] = analyze_passwords(system_info)
        except Exception as e:
            results["password"] = {"has_password_policy": False, "two_factor_enabled": False, "weaknesses": [], "risk_level": "high", "recommendations": [], "summary": f"Analyzer failed: {e}"}
        time.sleep(1.0)

        # Step 3
        progress_placeholder.markdown(run_streamlit_stepper_loader(3, "Assessing social engineering profiles and calculating email phishing risks..."), unsafe_allow_html=True)
        try:
            results["phishing"] = detect_phishing(system_info)
        except Exception as e:
            results["phishing"] = {"phishing_risk_level": "medium", "risk_factors": [], "recommendations": [], "summary": f"Detector failed: {e}"}
        time.sleep(1.0)

        # Step 4
        progress_placeholder.markdown(run_streamlit_stepper_loader(4, "Searching public database breach repositories for active credential leaks..."), unsafe_allow_html=True)
        try:
            results["breach"] = check_breaches(email, system_info)
        except Exception as e:
            results["breach"] = {"breached": False, "breach_count": 0, "breach_names": [], "data_exposed_types": [], "risk_assessment": "Failure.", "summary": f"Breach agent failed: {e}"}
        time.sleep(1.0)

        # Step 5
        progress_placeholder.markdown(run_streamlit_stepper_loader(5, "Compiling security compliance criteria and writing mitigation policies..."), unsafe_allow_html=True)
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
        time.sleep(1.0)

        # Step 6
        progress_placeholder.markdown(run_streamlit_stepper_loader(6, "Drafting employee awareness objectives and training timelines..."), unsafe_allow_html=True)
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
        time.sleep(1.0)

        # Step 7
        progress_placeholder.markdown(run_streamlit_stepper_loader(7, "Designing incident containment playbooks and finalizing crisis escalation channels..."), unsafe_allow_html=True)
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
        time.sleep(1.2)
        
        # Clear loading stepper animation
        progress_placeholder.empty()

        # Generate report PDF
        pdf_path = "outputs/reports/security_report.pdf"
        try:
            generate_report(system_info, results, pdf_path)
        except Exception as e:
            st.error(f"Error compiling PDF Report: {e}")
            pdf_path = None

        # Post results
        st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
        st.subheader("📊 Audit Dashboard")
        
        score = results["incident"]["security_score"]
        rating = results["incident"]["score_rating"]
        
        # Render Gauge widget
        st.markdown(render_gauge_svg(score, rating), unsafe_allow_html=True)
        
        # Render breakdown lists
        st.markdown("#### Score Deductions / Additions:")
        for rule in results["incident"]["score_breakdown"]:
            points_str = f"+{rule['points']}" if rule['points'] > 0 else f"{rule['points']}"
            st.markdown(f"- {rule['reason']}: `{points_str}` pts")
            
        st.divider()

        # Hear spoken summary audio trigger
        summary_spoken_text = (
            f"Security scan complete. The security score is {score} out of 100, which indicates a {rating} status. "
            f"Critical immediate action is recommended for your containment playbook. Please review the generated PDF report."
        )
        audio_file_path = speak_response(summary_spoken_text, language="en")
        if audio_file_path and os.path.exists(audio_file_path):
            st.audio(audio_file_path, format="audio/mp3")
            
        # Download PDF widget
        if pdf_path and os.path.exists(pdf_path):
            with open(pdf_path, "rb") as f:
                st.download_button(
                    label="📄 DOWNLOAD PDF REPORT",
                    data=f.read(),
                    file_name="Cybersecurity_Guardian_Report.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
        
        # Accordion sheets
        st.markdown("#### 🔍 Detailed Findings")
        
        with st.expander("🛡️ 1. Infrastructure Vulnerabilities", expanded=False):
            st.markdown(f"**Executive Summary:** {results['vulnerability']['summary']}")
            if results["vulnerability"]["vulnerabilities"]:
                for v in results["vulnerability"]["vulnerabilities"]:
                    st.markdown(f"**💥 {v['name']}** ({v['severity'].upper()})")
                    st.write(f"*Description:* {v['description']}")
                    st.write(f"*Mitigation:* {v['recommendation']}")
            else:
                st.write("No major outdated systems or endpoints identified.")

        with st.expander("🔑 2. Credential & Password Control Policies", expanded=False):
            st.markdown(f"**Executive Summary:** {results['password']['summary']}")
            st.write(f"Password Policy Enforced: **{results['password']['has_password_policy']}**")
            st.write(f"Multi-Factor Auth (2FA) Enforced: **{results['password']['two_factor_enabled']}**")
            st.write(f"Identity Risk Level: **{results['password']['risk_level'].upper()}**")
            if results["password"]["weaknesses"]:
                st.write("Weaknesses:")
                for w in results["password"]["weaknesses"]:
                    st.write(f"- {w}")
            if results["password"]["recommendations"]:
                st.write("Recommendations:")
                for r in results["password"]["recommendations"]:
                    st.write(f"- {r}")

        with st.expander("🎣 3. Human Factor Phishing Exposures", expanded=False):
            st.markdown(f"**Executive Summary:** {results['phishing']['summary']}")
            st.write(f"Phishing Susceptibility Level: **{results['phishing']['phishing_risk_level'].upper()}**")
            if results["phishing"]["risk_factors"]:
                st.write("Risk Factors:")
                for rf in results["phishing"]["risk_factors"]:
                    st.write(f"- {rf}")

        with st.expander("🛑 4. Public Leak & Breach History", expanded=False):
            st.markdown(f"**Exposure Summary:** {results['breach']['summary']}")
            st.write(f"Exposed Email Checked: `{email}`")
            st.write(f"Active compromises found: **{results['breach']['breach_count']}**")
            if results["breach"]["breach_names"]:
                st.write(f"Breached Databases: {', '.join(results['breach']['breach_names'])}")
            if results["breach"]["data_exposed_types"]:
                st.write(f"Exposed credentials fields: {', '.join(results['breach']['data_exposed_types'])}")
            st.write("Analysis:")
            st.write(results["breach"]["risk_assessment"])

        with st.expander("📜 5. Custom Security Policy Guidelines", expanded=False):
            policy_res = results["policy"]
            st.markdown(f"### {policy_res.get('policy_title', 'Security Policy Outline')}")
            if policy_res.get("policy_sections"):
                for section in policy_res["policy_sections"]:
                    st.markdown(f"**{section['heading']}**")
                    st.write(section["content"])
            else:
                st.write(policy_res.get("full_policy_text", ""))

        with st.expander("🎓 6. Employee Training Curriculum", expanded=False):
            st.markdown(f"**Rollout frequency:** {results['training']['summary']}")
            if results["training"]["modules"]:
                for m in results["training"]["modules"]:
                    st.markdown(f"**🎓 {m['title']}** ({m['duration_minutes']} mins)")
                    st.write(f"*Objective:* {m['description']}")
                    st.write(f"*Topics:* {', '.join(m['topics'])}")

        with st.expander("🚨 7. Incident Containment & Escalation Playbook", expanded=False):
            inc_plan = results["incident"]["incident_response_plan"]
            st.markdown(f"**Preparedness Statement:** {results['incident']['summary']}")
            st.markdown("**🏃 Immediate Containment Steps**")
            for step in inc_plan.get("immediate_steps", []):
                st.write(f"1. {step}")
            st.markdown("**📈 Emergency Escalation Channels**")
            for esc in inc_plan.get("escalation_path", []):
                st.write(f"- {esc}")
            st.markdown("**☎️ Critical Contacts Roster**")
            for contact in inc_plan.get("emergency_contacts_template", []):
                st.write(f"- {contact}")
                
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.info("👈 Enter company parameters on the left and submit to view risk profile details.")

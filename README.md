# AI Cybersecurity Guardian

**AI Cybersecurity Guardian** is an autonomous, multi-agent AI system that
monitors, analyzes, and responds to cybersecurity threats in real time. It
combines specialized agents (threat detection, vulnerability scanning, incident
response, and reporting) with a voice interface, enabling security teams to
interact with the system hands-free and receive spoken alerts alongside
structured written reports — all orchestrated through a single FastAPI backend.

---

## Quickstart

```bash
# 1. Clone the repo and enter the project directory
git clone <repo-url>
cd ai-cybersecurity-guardian

# 2. Create and activate a virtual environment (recommended)
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment variables
cp .env.example .env
# Edit .env and fill in your API keys

# 5. Run the application
python src/main.py
```

Reports are saved to `outputs/reports/`.

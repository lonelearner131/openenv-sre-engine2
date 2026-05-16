# 🚀 OpenEnv Autonomous SRE Pipeline

**Track 03: Multi-Agent Autonomy** *An event-driven, hierarchical multi-agent system that autonomously triages, investigates, and resolves infrastructure incidents without human intervention.*

---

## 📌 Executive Summary

Modern infrastructure incidents require rapid triage, deep log analysis, and precise remediation. We built a fully autonomous SRE (Site Reliability Engineering) pipeline that catches raw webhook alerts, spins up a team of specialized AI agents, and safely deploys fixes. 

By leveraging **FastAPI** for asynchronous event handling and **CrewAI** for hierarchical agent orchestration, this system reduces Mean Time To Resolution (MTTR) from hours to seconds.

## 🏗️ Architecture

1. **The Ingress (FastAPI):** A webhook listener catches incoming alerts (e.g., from PagerDuty or GitHub) and instantly returns a `202 Accepted` to prevent timeouts, passing the payload to a background task queue.
2. **The Brain (OpenRouter / Llama 3.3 70B):** We utilize Meta's open-weight Llama 3.3 70B model routed through OpenRouter for high-tier reasoning and strict JSON tool-calling.
3. **The Orchestration (CrewAI Hierarchical):** - A **Manager Agent** oversees the incident, ensuring subordinates don't hallucinate and actually execute their tools.
   - **Infrastructure Investigator:** Queries live simulator logs and inspects config files.
   - **Threat Intel Specialist:** Scours the web for documentation and root-cause analysis.
   - **Remediation Engineer:** Synthesizes the fix, submits it to the environment, and sends a post-mortem to the human team.
4. **The Side-Effects:** The system executes real HTTP calls to resolve the simulator environment and post incident reports to an external Webhook/Slack channel.

---

## ⚙️ Prerequisites

You will need Python 3.10, 3.11, or 3.12 installed. (Do not use Python 3.14).

You will also need three free API keys:
* **OpenRouter API Key** (For the LLM brain)
* **Tavily API Key** (For web search)
* **Webhook.site URL or Slack Webhook** (For the final notification)

---

## 🚀 Quickstart & Installation

**1. Clone the repository and navigate to the directory:**
```bash
git clone [https://github.com/lonelearner131/openenv-sre-engine2.git]
cd openenv-sre-engine2
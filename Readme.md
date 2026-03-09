# Poland Cyber Threat Intelligence (CTI) War Room - Mark 3

## Overview
This project is a fully containerized, AI-augmented Cyber Threat Intelligence (CTI) platform designed to simulate a modern Security Operations Center (SOC) environment. It autonomously generates, evaluates, enriches, and visualizes simulated cyber attacks targeting critical Polish infrastructure (e.g., Energy Grids, CERT/NASK).

The **Mark 3** architecture operates entirely on Docker microservices, featuring simulated OSINT data enrichment and a Generative AI SOC Analyst for autonomous Incident Response reporting.

## Key Architectural Features

* **DevOps & Microservices:** The entire platform (Database, Data Ingestion, Scoring Engine, API, and Dashboard) spins up synchronously with a single `docker-compose` command.
* **OSINT Data Enrichment:** The Risk Engine intercepts raw IPs and queries a simulated OSINT module to append context (e.g., "Tor Exit Node", "Known Botnet"). Risk scores are adjusted dynamically based on this intelligence.
* **Autonomous SOAR & AI Analyst:** Critical threats (Risk Score >= 90) trigger an automated LLM-based analysis. The system drafts a professional Incident Response Report and dispatches it instantly via Telegram webhook.
* **External Dynamic List (EDL) API:** A FastAPI instance serves as a machine-to-machine threat feed. It exposes blocked IPs in real-time, simulating how a CTI platform feeds perimeter firewalls (e.g., Palo Alto, Fortinet).
* **Geospatial War Room:** An asynchronous Streamlit dashboard providing a live global threat map, actor distribution metrics, and an automatically refreshing incident log.

## Tech Stack
* **Orchestration:** Docker, Docker Compose
* **Backend & API:** Python 3.10, FastAPI, Uvicorn
* **Database:** PostgreSQL (with JSONB), SQLAlchemy 2.0 (Asyncpg)
* **Frontend/Visualization:** Streamlit, Pandas
* **Integrations:** Telegram Bot API (Alerting)

## Security Considerations & Threat Model
As a cybersecurity project, it is critical to acknowledge the current architectural vulnerabilities of this MVP and the planned mitigations for a production environment:

1. **Unauthenticated API:** The current `api/v1/blocked-ips` endpoint is public. *Mitigation:* Implement JWT (JSON Web Tokens) or API Key authentication to prevent unauthorized threat feed consumption or DoS attacks.
2. **Database Port Exposure:** Port `5432` is mapped to the host in the current compose file for debugging. *Mitigation:* Remove host mapping to strictly isolate the database within the internal Docker network (Defense in Depth).
3. **Dashboard Hijacking:** The Streamlit War Room lacks native authentication. *Mitigation:* Deploy an Nginx Reverse Proxy with HTTP Basic Auth or integrate corporate SSO/OAuth2.
4. **Credential Management:** Hardcoded `.env` files are used for local testing. *Mitigation:* Migrate secrets to HashiCorp Vault or AWS Secrets Manager in production.

## Quick Start (Installation)

### 1. Clone the Repository
```bash
git clone [https://github.com/YOUR_USERNAME/poland-cti-mark1.git](https://github.com/mustafaefeercoban/poland-cti-mark1.git)
cd poland-cti-mark1

```

### 2. Environment Configuration

Create a `.env` file in the root directory. *(Ensure this file is in your `.gitignore`)*.

```text
DB_USER=cti_admin
DB_PASS=SuperSecret123
DB_HOST=cti_postgres
DB_PORT=5432
DB_NAME=poland_cti_db

TELEGRAM_TOKEN=your_telegram_bot_token_here
TELEGRAM_CHAT_ID=your_telegram_chat_id_here

```

### 3. Deploy the Infrastructure

Deploy the microservices stack:

```bash
docker compose up --build -d

```

## System Interfaces

Once running, access the interfaces at:

* **CTI War Room Dashboard:** `http://localhost:8501`
* **Firewall Threat Feed API:** `http://localhost:8000/api/v1/blocked-ips`
* **API Documentation (Swagger UI):** `http://localhost:8000/docs`

## Graceful Shutdown

```bash
docker compose down --remove-orphans

```

## Disclaimer

This project is a prototype designed strictly for educational purposes, portfolio demonstration, and architectural design practice. All attack data and IP addresses are synthetically generated.



Kodları GitHub'a atmadan önce `YOUR_USERNAME` yazan yeri kendi kullanıcı adınla değiştirmeyi unutma. Tüm süreci başarıyla tamamladın, staj mülakatlarında bu projeyi gururla sunabilirsin. Başka bir yardıma ihtiyacın olursa buradayım.

```
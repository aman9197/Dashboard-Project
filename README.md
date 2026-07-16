# AuraBI: AI-Powered Power BI Dashboard Generator

AuraBI is an enterprise AI agent orchestrator that translates natural language prompts into live Power BI dashboard visual layouts, automated metrics calculations, and daily refresh workflows.

---

## Directory Structure

* **`backend/`**: FastAPI REST API hosting the Groq LRM Orchestrator and the Hybrid RAG Database.
* **`frontend/`**: Beautiful glassmorphic UI interface built using Tailwind CSS design mockups.
* **`mcp-server/`**: Custom Model Context Protocol (MCP) server exposing Power BI REST API tools.

---

## User Integration Steps: Connecting Microsoft Production Tenant

To connect AuraBI to a live Microsoft Power BI/Entra ID production environment instead of the local mock sandbox, complete the following steps:

### 1. Register Microsoft Entra ID Application
1. Sign in to the [Azure Portal](https://portal.azure.com).
2. Go to **Microsoft Entra ID** > **App registrations** > Click **New registration**.
3. Set the application name (e.g. `AuraBI-Connector`).
4. Select account type: **Accounts in this organizational directory only (Single tenant)**.
5. Set Redirect URI (Web): `http://localhost:8000/api/auth/callback`.
6. Click **Register**.

### 2. Configure Permissions & Client Credentials
1. Go to **API permissions** > **Add a permission**.
2. Select **Microsoft Graph**:
   * Add delegated permissions: `User.Read`, `Mail.Send` (to allow sending dashboard update emails).
3. Select **Power BI Service**:
   * Add delegated permissions: `Report.ReadWrite.All`, `Dataset.ReadWrite.All`.
4. Click **Grant admin consent for <your-organization>**.
5. Go to **Certificates & secrets** > **New client secret** > Copy the generated secret value immediately.
6. Copy the **Application (client) ID** and **Directory (tenant) ID** from the App Overview page.

### 3. Enable Power BI Tenant Admin Settings
1. Log in to the [Power BI Admin Portal](https://app.powerbi.com/admin-portal).
2. Go to **Tenant settings**.
3. Under **Developer settings**, enable:
   * **Allow Service Principals to use Power BI APIs** (if utilizing App-Only credentials).
   * **Users can use the Power BI Model Context Protocol server endpoint (preview)**.

---

## Environment Variables Configuration

Copy `backend/.env.template` to `backend/.env` and update the parameters:

```env
GROQ_API_KEY=gsk_your_groq_api_key

# Microsoft Identity Integration (Entra ID)
ENTRA_CLIENT_ID=your_microsoft_entra_client_id
ENTRA_CLIENT_SECRET=your_microsoft_entra_client_secret
ENTRA_TENANT_ID=common
ENTRA_REDIRECT_URI=http://localhost:8000/api/auth/callback

# Security Configuration
SECRET_KEY=generate_a_random_jwt_signing_key
```

---

## Running AuraBI Locally

### Prerequisites
* Python 3.10+
* Git

### Step 1: Initialize MCP Server Virtual Environment
```bash
cd mcp-server
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
deactivate
cd ..
```

### Step 2: Initialize Backend & Seed glossary
```bash
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
python scripts/ingest_glossary.py
```

### Step 3: Run the Application
```bash
uvicorn app.main:app --reload
```
Browse to `http://localhost:8000` to access the interactive AuraBI panel.

---

## Running AuraBI via Docker Compose

Run the entire suite containerized with a single command:
```bash
docker-compose build
docker-compose up -d
```
The FastAPI backend will serve the frontend and start the scheduler at `http://localhost:8000`.

---

## Running Unit Tests
Validate the RAG compiler, self-healing loop, and routes:
```bash
cd backend
.\venv\Scripts\activate
python -m pytest tests/
```

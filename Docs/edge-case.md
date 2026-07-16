# Edge Cases, Corner Scenarios, and Recovery Guide

## Project Title
**AI-Powered Business Intelligence Dashboard Generator using Power BI, MCP, RAG, and LRM**

This document identifies potential edge cases, system limits, and failure modes across all phases of the project lifecycle. It outlines the specific triggers, impacts, and recovery strategies for each scenario.

---

## 1. Phase 1: Foundation & Identity (OAuth & Microsoft Entra ID)

### 1.1. Missing Admin Consent for OAuth Scopes
* **Trigger:** A user logs in, but the enterprise's IT tenant requires explicit administrator consent for Power BI or Graph API scopes (`Report.ReadWrite.All`, `Dataset.ReadWrite.All`, `Mail.Send`).
* **Impact:** Token generation fails or returns a token lacking necessary permissions, preventing dataset creation or report publishing.
* **Mitigation / Recovery:**
  * **Auth Flow Checks:** Capture specific OAuth error codes (e.g., `AADSTS65001`) indicating admin consent is required.
  * **Graceful UI Fallbacks:** Show an explanatory screen prompting the user to request their IT administrator to grant tenant-wide consent for the app, rather than displaying a generic connection error.

### 1.2. Access Token Expiration Mid-Session
* **Trigger:** An active dashboard generation session or a background daily refresh exceeds the lifetime of the Entra ID access token (typically 1 hour).
* **Impact:** Subsequent API requests to Power BI return HTTP 401 Unauthorized, halting the generation pipeline or scheduler midway.
* **Mitigation / Recovery:**
  * **Silent Token Acquisition:** Implement proactive token refresh checks. Use MSAL’s `acquireTokenSilent` before every Power BI REST API call.
  * **State Persistence:** Store current generation state in the database so that if a session must be restarted due to login timeout, the user does not lose progress.

---

## 2. Phase 2: Power BI MCP Server

### 2.1. Local Modeling MCP Server Connection Loss (Stdio Crash)
* **Trigger:** The local Power BI modeling MCP server process crashes, runs out of memory, or has its standard input/output streams blocked/closed.
* **Impact:** The IDE extension or agent-client loses the ability to execute model edits, create measures, or document schemas.
* **Mitigation / Recovery:**
  * **Auto-Restart Daemon:** Implement a supervisor loop on the client side that monitors the MCP process state and auto-restarts the stdio process if it terminates unexpectedly.
  * **Status Banner:** Show an active indicator in the developer view reflecting the MCP server health state.

### 2.2. Power BI REST API Rate Limits (HTTP 429)
* **Trigger:** The orchestrator or MCP server sends a rapid succession of API calls (e.g., creating datasets, adding visuals, and checking status concurrently).
* **Impact:** Power BI responds with `429 Too Many Requests` or blocks the Service Principal.
* **Mitigation / Recovery:**
  * **Token Bucket Rate Limiter:** Implement a rate-limiting middleware in the MCP Server wrapper to smooth outbound requests.
  * **Exponential Backoff:** Standardize a retry policy using exponential backoff with jitter on all 429 response codes.

---

## 3. Phase 3: RAG Engine & Data Ingestion

### 3.1. Schema Drift in Live Data Sources (Option 1)
* **Trigger:** An enterprise updates their production database schema (e.g., renaming `Sales` to `TotalSales`, changing column types from float to string, or dropping fields).
* **Impact:** Daily refreshes fail; existing visual configurations become invalid and throw rendering errors in Power BI.
* **Mitigation / Recovery:**
  * **Pre-Flight Schema Validation:** Before running the scheduled refresh, download the active schema and calculate its hash. Mismatches trigger a warning.
  * **AI Remapping Prompt:** Feed the old and new schemas to the Groq LRM. Generate a suggestion mapping file (e.g., "Remapped `Sales` to `TotalSales`") and present a "Resolve Drift" button to the user in the UI.

### 3.2. Malformed or Corrupted File Uploads (Option 2)
* **Trigger:** A user uploads an Excel or CSV file that has corrupted segments, uses uncommon delimiters (e.g., semicolons, pipe characters), or is encoded in UTF-16/ISO-8859-1.
* **Impact:** Backend ingestion script throws parsing errors, resulting in empty data schemas or blank vector store updates.
* **Mitigation / Recovery:**
  * **Parser Sniffing:** Use encoding detectors (e.g., `chardet`) and CSV delimiters sniffers (e.g., Python's `csv.Sniffer` or JS `papaparse` autodetect) before parsing.
  * **User Warnings:** Catch file-parsing errors early and display explicit feedback (e.g., "Encoding error. Please upload a UTF-8 encoded file").

### 3.3. Ambiguous Glossary or KPI Formulas
* **Trigger:** The RAG vector store contains conflicting definitions for the same business metric (e.g., "Margin" calculated as `Gross Margin` in one document and `Operating Margin` in another).
* **Impact:** Groq LRM retrieves conflicting DAX context, generating incorrect or contradictory formulas.
* **Mitigation / Recovery:**
  * **Namespace Partitioning:** Organise business glossaries by departments or workspace domains.
  * **Disambiguation Prompts:** Enforce system rules requiring the LRM to query the user if multiple matching calculations are returned: *"I found two calculations for Margin. Would you like to use Gross Margin or Operating Margin?"*

---

## 4. Phase 4: LRM Orchestration & Groq API

### 4.1. Groq API Outage or Rate Limit Violations
* **Trigger:** The system exceeds Groq API token quotas, or the Groq hosting service experiences temporary downtime.
* **Impact:** User prompts freeze, chat interactions fail, and dashboard generation requests are dropped.
* **Mitigation / Recovery:**
  * **Model Fallbacks:** Program an automatic fallback array. If `llama-3.1-70b-versatile` times out, failover to `llama-3.1-8b-instant` or another backup LLM provider.
  * **Queue Retries:** Route ad-hoc requests through a message broker (e.g. Celery / RabbitMQ) to allow queue retries during transient API outages.

### 4.2. Truncated or Malformed JSON Blueprints
* **Trigger:** The LRM outputs conversational text along with JSON, or hits its output token limit, truncating the JSON payload mid-brace.
* **Impact:** JSON parser fails, leading to backend exception crashes.
* **Mitigation / Recovery:**
  * **Strict JSON Mode:** Use Groq's `response_format={"type": "json_object"}`.
  * **JSON Repair Libraries:** Implement fallback parsers (e.g., `json-repair` in Python) to close missing brackets.
  * **Self-Correction Loop:** If validation fails, run a quick, low-cost fallback prompt passing the error and malformed JSON back to the LRM for correction.

---

## 5. Phase 5: Frontend UI & Power BI Embedded

### 5.1. Expiration of Power BI Embed Tokens
* **Trigger:** A user leaves the web app dashboard open for more than the lifetime of the Embed Token (typically 10-60 minutes).
* **Impact:** The embedded dashboard display throws an error screen or goes blank when the user tries to interact with it.
* **Mitigation / Recovery:**
  * **Token Expiration Handlers:** Register token expiration events with the `powerbi-client` JavaScript SDK.
  * **Silent Background Refresh:** Request a fresh token from the backend 5 minutes prior to expiration and call `report.setAccessToken(newToken)` in the frontend without reloading the page.

### 5.2. Viewport and Mobile Scaling Restrictions
* **Trigger:** The user accesses the web application and views the embedded dashboard on a mobile screen or tablet.
* **Impact:** Desktop visual layouts look squeezed, text is unreadable, and navigation slicers overlap.
* **Mitigation / Recovery:**
  * **Dynamic Mobile Layouts:** Configure the Power BI embedding settings to detect screen width and request the mobile layout view if the viewport is less than 768px:
    ```javascript
    const config = {
        type: 'report',
        settings: {
            layoutType: models.LayoutType.MobilePortrait
        }
    };
    ```

---

## 6. Phase 6: Notifications & Operations

### 6.1. Failed Email Delivery Notifications
* **Trigger:** An email address in the Option 1 distribution list is invalid, inactive, or the SMTP/Graph Mail API blocks the message due to attachment size/limitations.
* **Impact:** Stakeholders fail to receive the daily dashboard report.
* **Mitigation / Recovery:**
  * **Validation & Logging:** Validate email formats using regex and verify addresses using DNS checks where possible.
  * **Delivery Dashboard:** Display delivery logs in the Web App's configuration panel showing status updates (e.g., `Sent`, `Bounced`, `Rejected`).

### 6.2. Concurrent Refresh Collisions
* **Trigger:** A daily scheduled data refresh is currently executing while a user manually triggers a dashboard modification or manual refresh.
* **Impact:** Overwrite failures, dataset locks, or database timeout exceptions.
* **Mitigation / Recovery:**
  * **State Locking (Redis / Database):** Set a lock flag (`is_refreshing: true`) for the specific `dataset_id`. Disable manual edit and refresh actions in the UI while this flag is active.

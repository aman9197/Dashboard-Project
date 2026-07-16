# Phase-Wise Implementation Plan

## Project Title
**AI-Powered Business Intelligence Dashboard Generator using Power BI, MCP, RAG, and LRM**

This document outlines the step-by-step implementation plan for building the AI-Powered Power BI Dashboard Generation Platform. The plan is divided into six logical phases, focusing on using **Groq API** as the Large Reasoning Model (LRM) engine.

---

## Roadmap Overview

```mermaid
gantt
    title Project Implementation Timeline
    dateFormat  YYYY-MM-DD
    section Phase 1: Foundation
    Environment Setup & Groq SDK    :active, p1, 2026-07-16, 5d
    section Phase 2: Power BI MCP
    MCP Server Development          : p2, after p1, 7d
    section Phase 3: RAG Engine
    Metadata Vector Store Setup     : p3, after p2, 6d
    section Phase 4: LRM Orchestration
    Groq Planner & Tool Router      : p4, after p3, 8d
    section Phase 5: Frontend & Embed
    React UI & Power BI Embedded   : p5, after p4, 7d
    section Phase 6: Hardening
    Testing, Security & Deployment  : p6, after p5, 5d
```

---

## Phase 1: Environment Setup & Foundation
**Goal:** Establish the project structures, prepare API integrations, and verify Groq and system dependencies.

### Tasks & Deliverables
1. **Repository Setup:**
   - Initialize monorepo structure (e.g., `frontend/`, `backend/`, `mcp-server/`).
2. **Backend Framework Setup:**
   - Set up backend API template using **FastAPI** (Python) or **Express** (Node.js).
   - Install scheduling and task queue packages (e.g., **APScheduler**, **Celery**, or native event loops) to support daily cron jobs.
   - Install email notification dependencies (e.g., **Microsoft Graph SDK** or standard SMTP mailers).
3. **Groq API Integration:**
   - Install Groq SDK (`pip install groq` or `npm install groq`).
   - Create a helper module to manage Groq client instantiation.
   - Implement test functions to verify prompt completion using models like `llama-3.1-70b-versatile` or `llama-3.1-8b-instant`.
4. **Microsoft Identity Integration:**
   - Register the application in **Microsoft Entra ID (Azure AD)**.
   - Configure API permissions for Power BI Service (`Report.ReadWrite.All`, `Dataset.ReadWrite.All`) and Graph Mail (`Mail.Send`).
   - Implement basic OAuth 2.0 login redirect flow in the backend.

---

## Phase 2: Power BI MCP Server Development
**Goal:** Build a reusable Model Context Protocol (MCP) server that exposes Power BI API tools.

### Tasks & Deliverables
1. **MCP Server Boilerplate:**
   - Initialize the MCP server project using Python or TypeScript MCP SDKs.
2. **Implement Power BI Client Wrapper:**
   - Write standard wrappers for Power BI REST API endpoints.
3. **Define and Register MCP Tools:**
   - **`list_reports`**: Fetch reports from target workspace.
   - **`create_dataset`**: POST schema definition to create Power BI datasets.
   - **`update_dataset`**: Feed tables/rows into the created dataset.
   - **`publish_report`**: Create a report layout linked to the dataset.
   - **`update_visual` / `add_visual`**: Inject visual definitions (bar charts, line charts, cards, slicers) into the report metadata.
   - **`refresh_dataset`**: Trigger dataset refreshes on live client data sources (for Option 1).
   - **`manage_permissions`**: Add permissions and configure sharing parameters for target user lists.
4. **Local Verification:**
   - Test tools using the MCP Inspector tool to ensure they authenticate and run queries properly against a Power BI Developer sandbox.

---

## Phase 3: RAG (Retrieval-Augmented Generation) Engine Setup
**Goal:** Build the system that retrieves schema context and KPI definitions to ground Groq's queries.

### Tasks & Deliverables
1. **Vector Database Setup:**
   - Deploy a local or managed vector database (e.g., **Chroma**, **Pinecone**, or **pgvector**).
2. **Knowledge Base Schema & Glossary:**
   - Define structure for indexing schemas (table names, columns, data types).
   - Create a JSON/CSV business glossary containing KPI names, description summaries, and required **DAX formulas** (e.g., `Profit Margin = DIVIDE(SUM(Sales[Profit]), SUM(Sales[Revenue]))`).
3. **Ingestion Pipeline:**
   - Implement a script to embed the glossary and schemas using a free open-source embedding model (e.g., HuggingFace embeddings or SentenceTransformers) and store them in the vector DB.
4. **Dual Context Retriever Module:**
   - Build dual metadata extraction:
     - **For Option 1:** Query dataset schemas directly via the provided PROD/lower org dataset connection link.
     - **For Option 2:** Parse local uploaded files (CSV/Excel) to extract schema names and column mappings.
   - Ground Groq's queries using retrieved vector DB matching DAX/KPI formulas.

---

## Phase 4: Orchestrator & Groq LRM Reasoning Engine
**Goal:** Develop the core AI planner that connects user prompts, RAG context, and MCP tools, and orchestrate scheduled workflows.

### Tasks & Deliverables
1. **System Prompt Design:**
   - Draft a robust system prompt for **Groq LRM** containing instructions on dashboard best practices, layout grid coordinates, and formatting requirements.
2. **Agent Planning Loop:**
   - Write the orchestrator logic:
     - Receive prompt → query RAG for metadata → construct payload → call **Groq API**.
     - Groq returns a structured JSON blueprint containing visual layouts, data fields, and DAX calculations.
3. **MCP Tool Router:**
   - Build a parser in the backend to read Groq's JSON blueprint and call the matching Power BI MCP Server tools (e.g. `create_dataset` followed by `add_visual`).
4. **DAX/JSON Validation & Self-Healing:**
   - Write validation checks on DAX expressions. If a calculation is invalid, feed the error back to Groq for automatic self-healing.
5. **Background Workflow Scheduler & Mailer (Option 1):**
   - Create a scheduler daemon to run daily.
   - For configured Option 1 jobs: Trigger a refresh on the Power BI dataset, verify the refresh state, and generate the updated embed URL.
   - Connect to the Email Service to distribute the fresh dashboard links/PDF summaries to the configured user email list.

---

## Phase 5: Frontend UI & Power BI Embedded Integration
**Goal:** Create the user interface for toggling operational options, chatting with the data, and viewing reports.

### Tasks & Deliverables
1. **Conversational Dashboard Layout:**
   - Build a React/Next.js split UI.
   - Left side: Chat interface for conversational prompts ("Add a slicer for region").
   - Right side: Large container for rendering the generated report.
2. **Workflow Configuration View:**
   - Create UI toggles and input fields for:
     - **Option 1 (Automated Workflow):** Input text field for the PROD/lower org dataset link, refresh interval schedule picker, and user email distribution list text area.
     - **Option 2 (Manual Ad-hoc Mode):** Drag-and-drop file upload zone for CSV/Excel data connection.
3. **Power BI Embedded Integration:**
   - Use the **Power BI Javascript Client Library** (`powerbi-client`) to embed reports inside the UI using secure tokens.
   - Configure event listeners to capture click events or slicer changes inside the report.
4. **Conversational Refresh:**
   - Implement backend-to-frontend updates using WebSockets or SSE so that when Groq updates a visual via MCP, the UI triggers a live refresh of the embedded report.

---

## Phase 6: Integration, Testing & Security Hardening
**Goal:** Conduct end-to-end validation of both workflows, verify data privacy rules, and prepare for deployment.

### Tasks & Deliverables
1. **End-to-End Integration Testing:**
   - Test **Option 1**: Save a scheduled dataset link, trigger a mock cron job, and verify that the backend updates Power BI and distributes an email to the mock user list.
   - Test **Option 2**: Upload manual dataset → Request dashboard → View report → Refine visual conversationally → Verify changes in Power BI.
2. **Security & Data Minimization Auditing:**
   - Ensure **no raw database rows** are sent to the Groq API (only column names, data types, and schemas).
   - Verify token delegation: confirm user access token is passed down correctly to the Power BI REST API through the MCP server.
   - Ensure secure encrypted storage of connected client database credentials/links.
3. **Error Handling & Logs:**
   - Configure centralized logging for Groq API calls, RAG search latencies, and Power BI REST errors.
4. **Docker Deployment:**
   - Create Dockerfiles for the backend, frontend, and MCP server.
   - Document environment variables required (Groq API Key, Entra ID credentials, etc.) in a `README.md`.

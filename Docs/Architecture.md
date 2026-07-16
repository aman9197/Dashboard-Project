# Technical Architecture Document

## Project Title
**AI-Powered Business Intelligence Dashboard Generator using Power BI, MCP, RAG, and LRM**

---

### 1. System Architecture Overview

The platform uses a modular, multi-tier architecture to securely and dynamically translate natural language requests into production-grade Power BI dashboards. It supports two primary execution workflows:
1. **Option 1 (Automated Real-Time Pipeline):** Connects to client PROD/lower org datasets, runs daily queries on real-time data, and distributes fresh dashboards to a designated list of users.
2. **Option 2 (Ad-Hoc Manual Ingestion):** Processes manual dataset uploads (Excel, CSV) and creates dashboards on-demand.

The system integrates Large Reasoning Models (LRMs) via the **Groq API** for reasoning, Retrieval-Augmented Generation (RAG) for organizational context grounding, a custom Model Context Protocol (MCP) server for Power BI interactions, and a background scheduler/worker with email integration for automated daily reporting.

```mermaid
graph TB
    subgraph Client ["Client Interface"]
        UI["Web App UI (Conversational Chat + Power BI Embedded View + Option Settings)"]
    end

    subgraph Auth ["Identity & Access Management"]
        EntraID["Microsoft Entra ID (Azure AD / OAuth 2.0 / SSO / MFA)"]
    end

    subgraph Backend ["Backend AI Orchestration Layer"]
        AppServer["AI App Server (FastAPI / Node.js)"]
        Scheduler["Daily Workflow Scheduler / Worker"]
        RAG["RAG Engine (Metadata, Schema, KPI Glossary)"]
        VectorDB["Vector Database (Chroma / Pinecone / pgvector)"]
        LRM["LRM Engine (Groq API)"]
    end

    subgraph Notification ["Notification Services"]
        EmailService["Email Delivery Service (Gmail / MS Graph API)"]
    end

    subgraph MCP ["Model Context Protocol (MCP) Layer"]
        MCPServer["Power BI MCP Server"]
    end

    subgraph PowerBI ["Microsoft Power BI Cloud Service"]
        PBIREST["Power BI REST API"]
        PBIService["Power BI Service (Datasets, Reports)"]
    end

    subgraph Sources ["Enterprise Data Sources (Option 1)"]
        DBs["Databases (SQL Server, Snowflake, PostgreSQL)"]
        Files["Files (Excel, CSV, Blob Storage, OneDrive)"]
        SaaS["SaaS Applications (Salesforce, SAP, Dynamics 365)"]
    end

    %% Interactions
    UI -->|1. Authenticate| EntraID
    UI -->|2. Natural Language Prompt / Upload Data / Schedule| AppServer
    AppServer -->|3. Query Context| RAG
    RAG -->|Vector Search| VectorDB
    AppServer -->|4. Get Plan / Visual Blueprint| LRM
    AppServer -->|5. Connect & Process| Sources
    AppServer -->|6. Call Tools via MCP| MCPServer
    MCPServer -->|7. API Operations| PBIREST
    PBIREST -->|8. Create / Modify| PBIService
    PBIService -->|9. Return Embed Token & URL| UI
    
    %% Scheduled flow (Option 1)
    Scheduler -->|Trigger Daily Query| AppServer
    AppServer -->|Refresh / Fetch Data| PBIService
    AppServer -->|Send Fresh Dashboard Link| EmailService
    EmailService -->|Deliver Email| Users([List of Users])

    EntraID -.->|Validate Tokens| PBIService
    EntraID -.->|Validate Tokens| MCPServer
```

---

## 2. Core Architectural Components

### 2.1. Client Interface (Frontend Web Application)
* **Description:** A modern, conversational dashboard interface built using a framework such as Next.js or React.
* **Key Functionalities:**
  * Displays a side-by-side or split layout containing a conversational chat pane and a large Power BI Embedded visualization viewport.
  * Facilitates secure authentication flows via Microsoft Entra ID.
  * **Option Selection Interface:** Provides configuration panes for:
    * **Option 1 (Automated Workflow):** Input fields to paste PROD/lower org dataset connection links, configure daily query refresh timings, and specify user distribution email lists.
    * **Option 2 (Manual Ad-hoc Mode):** File upload zone supporting CSV and Excel file ingestion.
  * Employs the **Power BI Javascript Client Library** to securely embed reports, filter dashboards dynamically, and handle events.

### 2.2. Backend AI Orchestrator & Automation Layer
* **Description:** The central routing, execution, and scheduling engine of the system.
* **Key Functionalities:**
  * Coordinates data intake (connecting to Option 1 live datasets or parsing Option 2 manual files).
  * Manages conversational state, prompt assembly, and token quotas.
  * Interfaces with the RAG engine to ground the LRM's workspace understanding.
  * Acts as the MCP client, translating the LRM's plan into tool calls sent to the Power BI MCP Server.
  * **Workflow Scheduler (Option 1):** A background task worker (e.g., Celery, cron, or background threads) that executes daily refresh workflows.
  * **Email Distribution Engine (Option 1):** Integrates with Gmail API or Microsoft Graph Mail API to distribute links and summaries of the daily refreshed dashboards to the user list.

### 2.3. RAG (Retrieval-Augmented Generation) Engine
* **Description:** Grounding system that ensures generated dashboards conform to organizational standards, database schemas, and business metrics.
* **Data Retrieval Scope:**
  * **Data Schemas & Column Definitions:** Primary keys, foreign keys, and descriptions.
  * **Business Glossary & KPIs:** Formulas (e.g., DAX syntax for "Profit Margin") and definitions.
  * **Security Policies:** Row-Level Security (RLS) policies and user access levels.
  * **Design Checklists:** Allowed brand color themes, chart guidelines, and design templates.
* **Implementation:** Schema metadata and KPI definitions are vector-embedded and indexed in a vector store (e.g., pgvector or Pinecone) for context-aware retrieval during prompt execution.

### 2.4. LRM (Large Reasoning Model) Engine
* **Description:** Performs cognitive task planning, natural language interpretation, and code/configuration generation.
* **Key Functionalities:**
  * Extracts user constraints: dates, filters, metrics, and visual preferences.
  * Analyzes data schemas to suggest logical relationships and join strategies.
  * Recommends optimal chart selections based on visual best practices.
  * Outputs structural JSON blueprints defining Power BI visuals, layout coordinates, and metric definitions (DAX).

### 2.5. Model Context Protocol (MCP) Server
* **Description:** A reusable, standardized server implementing the Model Context Protocol (MCP) that wraps Power BI API capabilities into structured, tool-like interfaces for AI agents.
* **Exposed Tools:**
  | Tool Name | Input Parameters | Output / Action |
  | :--- | :--- | :--- |
  | `list_workspaces` | None | Lists available Power BI workspaces |
  | `list_reports` | `workspace_id` | Lists all reports in a workspace |
  | `create_dataset` | `workspace_id`, `schema_definition`, `data_source` | Generates a new dataset within Power BI |
  | `update_dataset` | `workspace_id`, `dataset_id`, `data_payload` | Refreshes or overwrites dataset contents |
  | `publish_report` | `workspace_id`, `dataset_id`, `report_name` | Creates and saves a new report layout |
  | `add_visual` | `report_id`, `visual_type`, `position_config`, `data_fields` | Appends a chart, slicer, table, or card |
  | `update_visual` | `report_id`, `visual_id`, `updated_properties` | Updates visual types, colors, or metrics |
  | `delete_visual` | `report_id`, `visual_id` | Removes a visual component from a canvas |
  | `refresh_dataset` | `dataset_id` | Triggers a scheduled or on-demand data refresh |
  | `manage_permissions` | `report_id`/`workspace_id`, `user_identity`, `role` | Grants or restricts dashboard access |

---

## 3. Detailed Data & Control Flow

The sequence diagram below represents the complete end-to-end execution of a user requesting a dashboard, followed by an iterative natural language adjustment.

```mermaid
sequenceDiagram
    autonumber
    actor User as Business User
    participant UI as Web Application UI
    participant Auth as Microsoft Entra ID
    participant App as Backend AI Orchestration
    participant RAG as RAG Engine
    participant LRM as LRM Engine
    participant MCP as Power BI MCP Server
    participant PBI as Power BI Service
    participant Email as Email Service

    %% Phase 1: Authentication
    User->>UI: Access Platform & Log In
    UI->>Auth: Request OAuth Token (SSO / MFA)
    Auth-->>UI: Return ID & Access Token
    
    %% Phase 2: Ingestion Choice
    alt Option 1: Live Org Dataset Workflow
        User->>UI: Input PROD/lower org link, daily schedule & email list
        UI->>App: Save workflow configuration (dataset link, cron, email list)
        App-->>UI: Confirm workflow established
    else Option 2: Manual Ad-Hoc Ingestion
        User->>UI: Upload dataset file (Excel/CSV)
        UI->>App: Ingest raw dataset & prompt
    end
    
    %% Phase 3: AI Generation Planning
    User->>UI: Enter natural language prompt
    UI->>App: Send prompt + metadata
    App->>RAG: Query Schema context, KPI Glossary & Templates
    RAG-->>App: Grounded Metadata & Definitions
    App->>LRM: Grounded System Prompt + User Prompt
    LRM-->>App: visual_layout_plan.json
    
    %% Phase 4: Power BI MCP Execution
    App->>MCP: call: create_dataset (dataset_schema)
    MCP->>PBI: POST /v1.0/myorg/groups/{id}/datasets
    PBI-->>MCP: Dataset ID created
    MCP-->>App: Dataset details
    
    App->>MCP: call: publish_report (dataset_id, visual_layout_plan)
    MCP->>PBI: POST /reports (Generate Layout Visuals)
    PBI-->>MCP: Report ID created & Embed URL
    MCP-->>App: Embed Metadata & Success Status
    
    %% Phase 5: Result Delivery
    App-->>UI: Live Power BI Report URL + Embed Token
    UI->>User: Display embedded, interactive Power BI report
    
    %% Phase 6: Scheduled Execution (Option 1 only)
    Note over App, PBI: Scheduled Loop (Option 1 - Daily Refresh)
    loop Every 24 Hours
        App->>PBI: Query dataset refresh / run real-time queries
        PBI-->>App: Return refreshed dataset status
        App->>Email: Send fresh dashboard report link / PDF snapshot
        Email->>User: Deliver notification email to distribution list
    end
    
    %% Phase 7: Iterative Modification Loop
    User->>UI: Chat Prompt: "Change bar chart to line chart"
    UI->>App: Send refinement request + Report ID
    App->>LRM: Refinement prompt + Current visual_layout_plan.json
    LRM-->>App: update_visual_plan.json (Delta changes)
    App->>MCP: call: update_visual (report_id, visual_id, properties)
    MCP->>PBI: PATCH /reports/{id}/pages/{pageName}/visuals/{visualName}
    PBI-->>MCP: Visual Updated successfully
    MCP-->>App: Success
    App-->>UI: Trigger Embedded Iframe Refresh
    UI->>User: Display updated line chart in real-time
```

---

## 4. API & Integration Matrix

The platform connects multiple cloud and AI ecosystems. The interface and API details are summarized below:

```
┌────────────────────────────────────────────────────────────────────────┐
│                        Microsoft Power BI APIs                         │
├──────────────────────────────────┬─────────────────────────────────────┤
│ Workspace Management             │ POST /v1.0/myorg/groups             │
│ Dataset & Schema Control         │ POST /v1.0/myorg/groups/{id}/datasets│
│ Layout Visuals CRUD              │ POST/PATCH/DELETE reports & pages   │
│ Security Permissions             │ POST /reports/{id}/users/update     │
└──────────────────────────────────┴─────────────────────────────────────┘
                                   │
                                   ▼
┌────────────────────────────────────────────────────────────────────────┐
│                        Microsoft Graph API                             │
├──────────────────────────────────┬─────────────────────────────────────┤
│ Identity Verification            │ GET /me                             │
│ Access Control / Memberships     │ GET /groups/{id}/members            │
│ Shared Resources                 │ GET /shares/{shareId}/driveItem     │
└──────────────────────────────────┴─────────────────────────────────────┘
                                   │
                                   ▼
┌────────────────────────────────────────────────────────────────────────┐
│                           AI Engine APIs                               │
├──────────────────────────────────┬─────────────────────────────────────┤
│ Intent & Text Processing          │ Groq API (e.g., Llama-3-70b-Instruct)│
│ Document Embedding / RAG         │ Groq API / Open-Source Embeddings   │
│ Vector Database                  │ Vector DB Query APIs                │
└──────────────────────────────────┴─────────────────────────────────────┘
```

---

## 5. Security & Compliance Architecture

Because the platform processes sensitive corporate datasets, security controls are built into every layer of the architecture.

> [!IMPORTANT]
> **Identity and Token Flow:** The platform relies entirely on OAuth 2.0 delegation. All interactions with the Power BI Service must use the authenticated user's Azure AD access token, ensuring the AI model cannot access databases or reports that the user themselves does not have permission to view.

### 5.1. Data Security & Encryption
* **Data in Transit:** Secured using TLS 1.3 for all REST API communication, database connections, and user traffic.
* **Data at Rest:** All data stored on the platform (including temporarily cached data and vector databases) is encrypted using AES-256 with Customer-Managed Keys (CMK) support.
* **Secrets Management:** Storage of client secrets, database passwords, and API keys is managed through cloud key stores like Azure Key Vault or AWS Secrets Manager.

### 5.2. AI Security (Safety & Alignment)
* **Prompt Sanitization:** System prompts enforce input-filtering to prevent prompt injection and unauthorized command execution.
* **Data Minimization:** No Raw Row Data is sent to the LRM. Only table structures, schemas, data types, and aggregated metadata (e.g. summaries, sample values) are sent to protect data privacy.
* **Hallucination Checking:** Generated DAX formulas are verified against a local parser before execution to ensure they do not reference non-existent fields.

---

## 6. Infrastructure & Deployment Model

The platform is designed to be cloud-agnostic, though it is optimized for deployment within Microsoft Azure due to its close integrations with Power BI and Entra ID.

### 6.1. Deployment Topology
* **Containerization:** The Application Server and MCP Server are packaged as Docker containers and deployed via Azure Container Apps or Kubernetes.
* **Serverless Backend:** Option to run Backend Orchestration logic using Serverless Functions (Azure Functions) to scale dynamically with user request volumes.
* **Vector Store:** Vector data is hosted securely in managed instances of pgvector (Azure Database for PostgreSQL) or Pinecone.

### 6.2. Network Security
* **Virtual Network (VNet):** The backend services run within a private virtual network.
* **Private Endpoints:** Connection to databases, vector stores, and Groq models occurs through Private Endpoints, bypassing public internet routing.

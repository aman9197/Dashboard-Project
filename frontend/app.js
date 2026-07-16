// AuraBI Frontend Application State
const state = {
    accessToken: localStorage.getItem("accessToken") || null,
    user: JSON.parse(localStorage.getItem("user")) || null,
    activeMode: "automated", // "automated" | "manual"
    uploadedFileSchema: null,
    isGenerating: false,
    reportActive: false
};

// DOM Elements
const btnLogin = document.getElementById("btn-login");
const loginText = document.getElementById("login-text");
const btnAutomated = document.getElementById("btn-automated");
const btnManual = document.getElementById("btn-manual");
const viewAutomated = document.getElementById("view-automated");
const viewManual = document.getElementById("view-manual");
const chatThread = document.getElementById("chat-thread");
const chatInput = document.getElementById("chat-input");
const btnSend = document.getElementById("btn-send");
const canvasEmptyState = document.getElementById("canvas-empty-state");
const canvasShimmerState = document.getElementById("canvas-shimmer-state");
const canvasReportView = document.getElementById("canvas-report-view");
const reportIframe = document.getElementById("report-iframe");
const canvasTitle = document.getElementById("canvas-title");
const dropzone = document.getElementById("dropzone");
const fileInput = document.getElementById("file-input");
const uploadStatusList = document.getElementById("upload-status-list");
const btnNewAnalysis = document.getElementById("btn-new-analysis");
const btnPublishWeb = document.getElementById("btn-publish-web");
const inputDb = document.getElementById("input-db");
const inputCron = document.getElementById("input-cron");
const inputEmail = document.getElementById("input-email");
const btnSaveSchedule = document.getElementById("btn-save-schedule");

// 1. Initial State Sync & Auth URL Exchange
function init() {
    // Parse redirect query parameters from backend OAuth callback
    const urlParams = new URLSearchParams(window.location.search);
    const token = urlParams.get("access_token");
    const name = urlParams.get("name");
    const email = urlParams.get("email");

    if (token) {
        state.accessToken = token;
        state.user = { name, email };
        localStorage.setItem("accessToken", token);
        localStorage.setItem("user", JSON.stringify(state.user));
        // Clean URL query parameters
        window.history.replaceState({}, document.title, window.location.pathname);
    }

    updateAuthUI();
    setupEventListeners();
}

function updateAuthUI() {
    if (state.accessToken && state.user) {
        btnLogin.classList.add("bg-secondary-container", "text-secondary");
        btnLogin.classList.remove("bg-primary");
        loginText.innerText = state.user.name || state.user.email || "Signed In";
    } else {
        btnLogin.classList.remove("bg-secondary-container", "text-secondary");
        btnLogin.classList.add("bg-primary");
        loginText.innerText = "Sign In with Microsoft";
    }
}

// 2. Authentication Event Handler
async function handleLoginClick() {
    if (state.accessToken) {
        // Log out
        state.accessToken = null;
        state.user = null;
        localStorage.removeItem("accessToken");
        localStorage.removeItem("user");
        updateAuthUI();
        appendSystemMessage("You have been signed out.");
        return;
    }

    try {
        btnLogin.disabled = true;
        loginText.innerText = "Redirecting...";
        const resp = await fetch("/api/auth/login");
        const data = await resp.json();
        if (data.auth_url) {
            window.location.href = data.auth_url;
        } else {
            throw new Error("Missing auth redirect URL");
        }
    } catch (err) {
        console.error(err);
        appendSystemMessage("Failed to initiate Microsoft login flow.");
        btnLogin.disabled = false;
        updateAuthUI();
    }
}

// 3. Mode Toggles
function setMode(mode) {
    state.activeMode = mode;
    if (mode === "automated") {
        btnAutomated.classList.add("bg-secondary-container/30", "text-secondary", "border", "border-secondary/20");
        btnAutomated.classList.remove("text-on-surface-variant");
        btnManual.classList.remove("bg-secondary-container/30", "text-secondary", "border", "border-secondary/20");
        btnManual.classList.add("text-on-surface-variant");
        viewAutomated.classList.remove("hidden");
        viewManual.classList.add("hidden");
        appendSystemMessage("Switched data engine to: Daily Scheduled Pipeline.");
    } else {
        btnManual.classList.add("bg-secondary-container/30", "text-secondary", "border", "border-secondary/20");
        btnManual.classList.remove("text-on-surface-variant");
        btnAutomated.classList.remove("bg-secondary-container/30", "text-secondary", "border", "border-secondary/20");
        btnAutomated.classList.add("text-on-surface-variant");
        viewManual.classList.remove("hidden");
        viewAutomated.classList.add("hidden");
        appendSystemMessage("Switched data engine to: Ad-hoc Manual Ingestion. Please drag/drop a CSV or Excel file.");
    }
}

// 4. Ingestion / Upload handling
function setupDragAndDrop() {
    dropzone.addEventListener("click", () => fileInput.click());

    fileInput.addEventListener("change", (e) => {
        if (e.target.files.length > 0) {
            handleFileUpload(e.target.files[0]);
        }
    });

    dropzone.addEventListener("dragover", (e) => {
        e.preventDefault();
        dropzone.classList.add("border-tertiary/50", "bg-surface-variant/20");
    });

    dropzone.addEventListener("dragleave", () => {
        dropzone.classList.remove("border-tertiary/50", "bg-surface-variant/20");
    });

    dropzone.addEventListener("drop", (e) => {
        e.preventDefault();
        dropzone.classList.remove("border-tertiary/50", "bg-surface-variant/20");
        if (e.dataTransfer.files.length > 0) {
            handleFileUpload(e.dataTransfer.files[0]);
        }
    });
}

async function handleFileUpload(file) {
    // Show upload progress simulation
    uploadStatusList.innerHTML = `
        <div class="p-3 glass-card rounded-xl flex items-center justify-between">
            <div class="flex items-center gap-3 overflow-hidden">
                <span class="material-symbols-outlined text-tertiary">description</span>
                <div class="truncate">
                    <p class="text-body-sm font-medium truncate">${file.name}</p>
                    <div class="w-32 h-1 bg-white/10 rounded-full mt-1 overflow-hidden">
                        <div id="upload-progress-bar" class="h-full bg-tertiary w-[10%] transition-all duration-300"></div>
                    </div>
                </div>
            </div>
            <span id="upload-progress-pct" class="text-label-md text-tertiary">10%</span>
        </div>
    `;

    const progressPct = document.getElementById("upload-progress-pct");
    const progressBar = document.getElementById("upload-progress-bar");

    // Simulate progress ticks
    let progress = 10;
    const interval = setInterval(() => {
        progress += 15;
        if (progress >= 95) {
            clearInterval(interval);
            progress = 95;
        }
        progressBar.style.width = `${progress}%`;
        progressPct.innerText = `${progress}%`;
    }, 150);

    try {
        const formData = new FormData();
        formData.append("file", file);

        const resp = await fetch("/api/upload", {
            method: "POST",
            body: formData
        });
        
        clearInterval(interval);
        progressBar.style.width = "100%";
        progressPct.innerText = "100%";

        if (!resp.ok) throw new Error("Upload failed");
        
        const data = await resp.json();
        state.uploadedFileSchema = data.schema;
        canvasTitle.innerText = `${file.name} - Synthesized`;

        appendAIMessage(`Successfully ingested **${file.name}**. I detected **${data.schema.columns.length} columns** with **${data.schema.row_count} rows**. What insights would you like to build on this dataset?`);
    } catch (err) {
        clearInterval(interval);
        uploadStatusList.innerHTML = `<p class="text-xs text-red-400">Failed to parse uploaded dataset file.</p>`;
        appendSystemMessage("Dataset file processing failed.");
    }
}

// 5. Conversational chat interface
async function handleSendMessage(customPrompt = null) {
    const text = customPrompt || chatInput.value.trim();
    if (!text || state.isGenerating) return;

    chatInput.value = "";
    chatInput.style.height = "auto";
    appendUserMessage(text);

    // Prepare context based on active engine mode
    let schemaContext = state.uploadedFileSchema;
    if (state.activeMode === "automated" && !schemaContext) {
        // If daily pipeline and no manual file uploaded, query the simulated postgres schema
        schemaContext = {
            "table_name": "Sales",
            "connection_link": inputDb.value
        };
    }

    state.isGenerating = true;
    showTypingIndicator();
    showCanvasState("shimmer");

    try {
        const payload = {
            prompt: text,
            schema_metadata: schemaContext,
            mode: state.activeMode,
            access_token: state.accessToken
        };

        const resp = await fetch("/api/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });

        removeTypingIndicator();

        if (!resp.ok) throw new Error("Chat routing request failed.");
        const data = await resp.json();

        appendAIMessage(data.reply);

        if (data.report_url) {
            reportIframe.src = data.report_url;
            showCanvasState("report");
            state.reportActive = true;
        } else {
            showCanvasState("empty");
        }
    } catch (err) {
        console.error(err);
        removeTypingIndicator();
        appendAIMessage("Sorry, I encountered an error while synthesizing visual plans.");
        showCanvasState("empty");
    } finally {
        state.isGenerating = false;
    }
}

// 6. Presentation view toggles
function showCanvasState(mode) {
    canvasEmptyState.classList.add("hidden");
    canvasShimmerState.classList.add("hidden");
    canvasReportView.classList.add("hidden");

    if (mode === "empty") {
        canvasEmptyState.classList.remove("hidden");
    } else if (mode === "shimmer") {
        canvasShimmerState.classList.remove("hidden");
    } else if (mode === "report") {
        canvasReportView.classList.remove("hidden");
    }
}

// 7. Message bubble builders
function appendUserMessage(text) {
    const time = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    const div = document.createElement("div");
    div.className = "flex flex-col gap-2 items-end max-w-[90%] ml-auto";
    div.innerHTML = `
        <div class="bg-secondary-container text-white p-4 rounded-2xl rounded-tr-none shadow-md">
            <p class="text-body-md">${text}</p>
        </div>
        <span class="text-[10px] text-on-surface-variant/60 mr-1">User • ${time}</span>
    `;
    chatThread.appendChild(div);
    chatThread.scrollTop = chatThread.scrollHeight;
}

function appendAIMessage(htmlText) {
    const time = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    const div = document.createElement("div");
    div.className = "flex flex-col gap-2 max-w-[90%]";
    div.innerHTML = `
        <div class="glass-card p-4 rounded-2xl rounded-tl-none">
            <p class="text-body-md">${htmlText}</p>
        </div>
        <span class="text-[10px] text-on-surface-variant/60 ml-1">AI Agent • ${time}</span>
    `;
    chatThread.appendChild(div);
    chatThread.scrollTop = chatThread.scrollHeight;
}

function appendSystemMessage(text) {
    const div = document.createElement("div");
    div.className = "text-center text-[11px] text-tertiary/70 my-2";
    div.innerText = `[System] ${text}`;
    chatThread.appendChild(div);
    chatThread.scrollTop = chatThread.scrollHeight;
}

function showTypingIndicator() {
    const div = document.createElement("div");
    div.id = "typing-indicator";
    div.className = "flex gap-3 items-center text-tertiary/70";
    div.innerHTML = `
        <div class="flex gap-1">
            <span class="w-1.5 h-1.5 bg-tertiary rounded-full animate-bounce" style="animation-delay: 0.1s"></span>
            <span class="w-1.5 h-1.5 bg-tertiary rounded-full animate-bounce" style="animation-delay: 0.2s"></span>
            <span class="w-1.5 h-1.5 bg-tertiary rounded-full animate-bounce" style="animation-delay: 0.3s"></span>
        </div>
        <span class="text-label-md italic">Synthesizing data model...</span>
    `;
    chatThread.appendChild(div);
    chatThread.scrollTop = chatThread.scrollHeight;
}

function removeTypingIndicator() {
    const el = document.getElementById("typing-indicator");
    if (el) el.remove();
}

// 8. Event binding
function setupEventListeners() {
    btnLogin.addEventListener("click", handleLoginClick);
    btnAutomated.addEventListener("click", () => setMode("automated"));
    btnManual.addEventListener("click", () => setMode("manual"));

    btnSend.addEventListener("click", () => handleSendMessage());
    chatInput.addEventListener("keydown", (e) => {
        if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault();
            handleSendMessage();
        }
    });

    btnNewAnalysis.addEventListener("click", () => {
        state.uploadedFileSchema = null;
        state.reportActive = false;
        uploadStatusList.innerHTML = "";
        fileInput.value = "";
        canvasTitle.innerText = "Active Workspace Canvas";
        reportIframe.src = "";
        showCanvasState("empty");
        chatThread.innerHTML = `
            <div class="flex flex-col gap-2 max-w-[90%]">
                <div class="glass-card p-4 rounded-2xl rounded-tl-none">
                    <p class="text-body-md">Reset complete. Provide a database details or upload a csv file to generate dashboard visuals.</p>
                </div>
                <span class="text-[10px] text-on-surface-variant/60 ml-1">AI Agent • Canvas Cleaned</span>
            </div>
        `;
    });

    btnPublishWeb.addEventListener("click", () => {
        if (!state.reportActive) {
            alert("No report generated yet! Ask AuraBI to build a dashboard first.");
            return;
        }
        alert("Success! Generated Public URL: https://app.powerbi.com/view?r=mock-embed-token-active-sharing");
    });

    btnSaveSchedule.addEventListener("click", async () => {
        const db = inputDb.value.trim();
        const cron = inputCron.value.trim();
        const email = inputEmail.value.trim();
        
        try {
            btnSaveSchedule.disabled = true;
            btnSaveSchedule.innerText = "Saving Schedule...";
            const resp = await fetch("/api/schedule", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    connection_link: db,
                    cron: cron,
                    emails: email,
                    report_name: "Daily Sales Summary Dashboard"
                })
            });
            const data = await resp.json();
            btnSaveSchedule.disabled = false;
            btnSaveSchedule.innerText = "Save Scheduled Pipeline";
            if (resp.ok) {
                appendSystemMessage(`Scheduled pipeline saved! Refresh schedule: ${cron}`);
                alert(data.message);
            } else {
                throw new Error(data.detail || "Failed to save schedule");
            }
        } catch (err) {
            console.error(err);
            btnSaveSchedule.disabled = false;
            btnSaveSchedule.innerText = "Save Scheduled Pipeline";
            appendSystemMessage("Failed to save scheduled pipeline.");
        }
    });

    // Suggestion pills binding
    document.querySelectorAll(".suggestion-pill").forEach(pill => {
        pill.addEventListener("click", () => {
            handleSendMessage(pill.innerText);
        });
    });

    setupDragAndDrop();
}

// Start application
window.addEventListener("DOMContentLoaded", init);

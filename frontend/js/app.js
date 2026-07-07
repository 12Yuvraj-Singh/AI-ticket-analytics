// Global Application State
let tickets = [];
let stats = {
    todayTickets: 3241,
    monthlyTickets: 2145763,
    resolved: 93.8,
    escalated: 6.2,
    accuracy: 93.8,
    responseTime: 1.34,
    resolvedCount: 0,
    escalatedCount: 0,
    category_distribution: {}
};
let engineStatus = {
    database: "Connecting",
    ocr: "Ready",
    llm: "Connecting",
    knowledgeBase: "Loaded"
};

let selectedFile = null;
let activeFilter = "all";
let activePrioFilter = "all";
let searchQuery = "";
let selectedTicket = null;

// Initialize Page
document.addEventListener("DOMContentLoaded", () => {
    fetchTickets();
    fetchAnalytics();
    fetchEngineStatus();
    setupEventListeners();
    
    // Header Time Widget
    const timeWidget = document.getElementById("current-time");
    const updateTime = () => {
        const now = new Date();
        const days = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
        timeWidget.textContent = `${days[now.getDay()]} ${now.toUTCString().slice(17, 22)} UTC`;
    };
    updateTime();
    setInterval(updateTime, 60000);
});

// Setup DOM Listeners
function setupEventListeners() {
    // Form Inputs Validation Triggers
    const form = document.getElementById("ticket-form");
    const company = document.getElementById("company");
    const email = document.getElementById("email");
    const title = document.getElementById("title");
    const description = document.getElementById("description");

    [company, email, title, description].forEach(input => {
        input.addEventListener("input", validateForm);
        input.addEventListener("blur", (e) => {
            e.target.dataset.touched = "true";
            validateForm();
        });
    });

    // Dropzone logic
    const dropzone = document.getElementById("dropzone");
    const fileInput = document.getElementById("attachment");
    const removeFileBtn = document.getElementById("remove-file");

    dropzone.addEventListener("click", () => fileInput.click());
    dropzone.addEventListener("dragover", (e) => {
        e.preventDefault();
        dropzone.classList.add("dragover");
    });
    dropzone.addEventListener("dragleave", () => dropzone.classList.remove("dragover"));
    dropzone.addEventListener("drop", (e) => {
        e.preventDefault();
        dropzone.classList.remove("dragover");
        if (e.dataTransfer.files.length > 0) {
            selectedFile = e.dataTransfer.files[0];
            updateFilePreview();
            validateForm();
        }
    });

    fileInput.addEventListener("change", () => {
        if (fileInput.files.length > 0) {
            selectedFile = fileInput.files[0];
            updateFilePreview();
            validateForm();
        }
    });

    removeFileBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        selectedFile = null;
        fileInput.value = "";
        updateFilePreview();
        validateForm();
    });

    // Ingest Form Submit
    form.addEventListener("submit", handleFormSubmit);

    // Modal Close
    document.getElementById("close-modal").addEventListener("click", () => {
        document.getElementById("inspector-modal").style.display = "none";
    });
    document.getElementById("inspector-modal").addEventListener("click", (e) => {
        if (e.target.id === "inspector-modal") {
            document.getElementById("inspector-modal").style.display = "none";
        }
    });

    // Filters Tabs
    const filterBtns = document.querySelectorAll(".queue-filters .filter-btn");
    filterBtns.forEach(btn => {
        btn.addEventListener("click", () => {
            filterBtns.forEach(b => b.classList.remove("active"));
            btn.classList.add("active");
            activeFilter = btn.dataset.filter;
            renderTickets();
        });
    });

    // Priority filter badges
    const prioBtns = document.querySelectorAll(".filter-btn-prio");
    prioBtns.forEach(btn => {
        btn.addEventListener("click", () => {
            prioBtns.forEach(b => b.classList.remove("active"));
            btn.classList.add("active");
            activePrioFilter = btn.dataset.prio;
            renderTickets();
        });
    });

    // Search query
    const searchInput = document.getElementById("search-input");
    searchInput.addEventListener("input", (e) => {
        searchQuery = e.target.value.toLowerCase();
        renderTickets();
    });

    // Feedback
    document.getElementById("feedback-accept-btn").addEventListener("click", () => submitFeedback(true));
    document.getElementById("feedback-reject-btn").addEventListener("click", () => submitFeedback(false));
}

// Inline Form Validation
function validateForm() {
    const company = document.getElementById("company");
    const email = document.getElementById("email");
    const title = document.getElementById("title");
    const description = document.getElementById("description");
    const submitBtn = document.getElementById("submit-ticket-btn");

    let isValid = true;

    // Company Check
    const companyErr = document.getElementById("company-err");
    if (company.dataset.touched === "true" && !company.value.trim()) {
        companyErr.textContent = "Company name is required";
        companyErr.style.display = "block";
        isValid = false;
    } else {
        companyErr.style.display = "none";
    }

    // Email Check
    const emailErr = document.getElementById("email-err");
    const isEmailValid = /\S+@\S+\.\S+/.test(email.value);
    if (email.dataset.touched === "true" && !email.value.trim()) {
        emailErr.textContent = "Email is required";
        emailErr.style.display = "block";
        isValid = false;
    } else if (email.dataset.touched === "true" && !isEmailValid) {
        emailErr.textContent = "Invalid email structure";
        emailErr.style.display = "block";
        isValid = false;
    } else {
        emailErr.style.display = "none";
    }

    // Title Check
    const titleErr = document.getElementById("title-err");
    if (title.dataset.touched === "true" && !title.value.trim()) {
        titleErr.textContent = "Issue summary title is required";
        titleErr.style.display = "block";
        isValid = false;
    } else {
        titleErr.style.display = "none";
    }

    // Description Check
    const descErr = document.getElementById("description-err");
    if (description.dataset.touched === "true" && !description.value.trim()) {
        descErr.textContent = "Detailed description is required";
        descErr.style.display = "block";
        isValid = false;
    } else {
        descErr.style.display = "none";
    }

    // Verify all filled
    if (!company.value.trim() || !email.value.trim() || !isEmailValid || !title.value.trim() || !description.value.trim()) {
        isValid = false;
    }

    submitBtn.disabled = !isValid;
}

// Show/Hide File Previews
function updateFilePreview() {
    const banner = document.getElementById("file-preview");
    const nameSpan = document.getElementById("selected-file-name");

    if (selectedFile) {
        nameSpan.textContent = selectedFile.name;
        banner.style.display = "flex";
    } else {
        banner.style.display = "none";
    }
}

// Ingest ticket form submit
async function handleFormSubmit(e) {
    e.preventDefault();
    const form = e.currentTarget;
    const formData = new FormData(form);

    // Show pipeline modal
    const pipelineModal = document.getElementById("pipeline-modal");
    pipelineModal.style.display = "flex";

    const steps = [
        "step-upload", "step-ocr", "step-cleaning", "step-class", "step-embed", "step-rag", "step-llm"
    ];

    steps.forEach(id => {
        const el = document.getElementById(id);
        el.className = "step-node";
    });

    const sleep = (ms) => new Promise(res => setTimeout(res, ms));

    try {
        // Step 1: Uploading
        document.getElementById("step-upload").className = "step-node active";
        await sleep(350);
        document.getElementById("step-upload").className = "step-node completed";

        // Step 2: OCR
        document.getElementById("step-ocr").className = "step-node active";
        await sleep(selectedFile ? 500 : 150);
        document.getElementById("step-ocr").className = "step-node completed";

        // Step 3: Cleaning
        document.getElementById("step-cleaning").className = "step-node active";
        await sleep(300);
        document.getElementById("step-cleaning").className = "step-node completed";

        // Step 4: Classification
        document.getElementById("step-class").className = "step-node active";
        await sleep(300);
        document.getElementById("step-class").className = "step-node completed";

        // Step 5: Embedding
        document.getElementById("step-embed").className = "step-node active";
        await sleep(200);
        document.getElementById("step-embed").className = "step-node completed";

        // Step 6: RAG search
        document.getElementById("step-rag").className = "step-node active";
        await sleep(300);
        document.getElementById("step-rag").className = "step-node completed";

        // Step 7: LLM Answer
        document.getElementById("step-llm").className = "step-node active";

        const response = await fetch('/api/tickets', {
            method: 'POST',
            body: formData
        });

        if (!response.ok) throw new Error("API resolution failure");

        document.getElementById("step-llm").className = "step-node completed";
        await sleep(200);

        // Reset
        form.reset();
        selectedFile = null;
        updateFilePreview();
        validateForm();

        // Clear touched state
        const company = document.getElementById("company");
        const email = document.getElementById("email");
        const title = document.getElementById("title");
        const description = document.getElementById("description");
        [company, email, title, description].forEach(input => delete input.dataset.touched);

        addToast("Ticket ingested and processed successfully");
        fetchTickets();
        fetchAnalytics();
    } catch (err) {
        addToast("Ingestion failure: " + err.message, "error");
    } finally {
        pipelineModal.style.display = "none";
    }
}

// Fetch lists of tickets
async function fetchTickets() {
    try {
        const response = await fetch('/api/tickets');
        tickets = await response.json();
        renderTickets();
    } catch (err) {
        console.error("Failed loading tickets queue log", err);
    }
}

// Render dynamic tickets in Queue panel
function renderTickets() {
    const listContainer = document.getElementById("ticket-list-container");
    const countBadge = document.getElementById("queue-count");
    listContainer.innerHTML = "";

    const filtered = tickets.filter(t => {
        if (activeFilter !== "all" && t.status !== activeFilter) return false;
        if (activePrioFilter !== "all" && t.priority !== activePrioFilter) return false;
        if (searchQuery) {
            const idStr = `#${t.ticketId}`;
            return t.title.toLowerCase().includes(searchQuery) ||
                   t.company.toLowerCase().includes(searchQuery) ||
                   t.category.toLowerCase().includes(searchQuery) ||
                   idStr.includes(searchQuery);
        }
        return true;
    });

    countBadge.textContent = `${filtered.length} ticket${filtered.length !== 1 ? 's' : ''}`;

    if (filtered.length === 0) {
        listContainer.innerHTML = `
            <p class="text-center text-xs text-gray-400 py-8 font-medium">No tickets in this queue.</p>
        `;
        return;
    }

    filtered.forEach(ticket => {
        const card = document.createElement("div");
        card.className = "ticket-card";
        card.addEventListener("click", () => openTicketInspector(ticket));

        const dateObj = new Date(ticket.createdAt);
        const formattedDate = dateObj.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) + ' - ' + dateObj.toLocaleDateString([], { month: 'short', day: 'numeric' });

        const statusClass = ticket.status === 'Resolved' ? 'badge resolved' : 'badge escalated';
        const prioClass = (ticket.priority === 'Critical' || ticket.priority === 'High') ? 'badge critical' : 'badge';

        card.innerHTML = `
            <div class="ticket-card-header">
                <span class="ticket-card-title">${escapeHTML(ticket.title)}</span>
                <span class="${statusClass}">${ticket.status}</span>
            </div>
            <div class="ticket-body-snippet">
                ${escapeHTML(ticket.description.slice(0, 100))}${ticket.description.length > 100 ? '...' : ''}
            </div>
            <div class="ticket-meta">
                <span class="badge" style="background: rgba(75, 85, 99, 0.08); border-color: rgba(75, 85, 99, 0.15); color: #374151;">${ticket.category}</span>
                <span>#${ticket.ticketId}</span>
                <span>•</span>
                <span>${escapeHTML(ticket.company)}</span>
                <span>•</span>
                <span>${formattedDate}</span>
                <span>•</span>
                <span class="${prioClass}">${ticket.priority}</span>
            </div>
        `;
        listContainer.appendChild(card);
    });
}

// Fetch stats card numbers and updates SVG charts
async function fetchAnalytics() {
    try {
        const response = await fetch('/api/dashboard');
        stats = await response.json();
        
        document.getElementById("stat-monthly").textContent = stats.monthlyTickets.toLocaleString();
        document.getElementById("stat-today").textContent = stats.todayTickets;
        document.getElementById("stat-resolved-rate").textContent = `${stats.resolved}%`;
        document.getElementById("stat-escalated-rate").textContent = `${stats.escalated}%`;
        document.getElementById("stat-resolved-count").textContent = `${stats.resolvedCount} tickets resolved`;
        document.getElementById("stat-escalated-count").textContent = `${stats.escalatedCount} tickets escalated`;
        document.getElementById("stat-latency").textContent = `${stats.responseTime}s`;

        // Update Pie chart dashboard segment indicators if required
    } catch (err) {
        console.error("Failed loading analytics", err);
    }
}

// Fetch engine connection states
async function fetchEngineStatus() {
    try {
        const response = await fetch('/api/status');
        engineStatus = await response.json();
        
        document.getElementById("status-llm").textContent = engineStatus.llm;
        document.getElementById("status-database").textContent = engineStatus.database;
        document.getElementById("status-ocr").textContent = engineStatus.ocr;
        document.getElementById("status-kb").textContent = engineStatus.knowledgeBase;
    } catch (err) {
        console.error("Failed loading engine health check status", err);
    }
}

// Inspector Modal details mapping
function openTicketInspector(ticket) {
    selectedTicket = ticket;

    document.getElementById("modal-ticket-id").textContent = `Ticket #${ticket.ticketId}`;
    document.getElementById("modal-ticket-title").textContent = ticket.title;
    document.getElementById("modal-company").textContent = ticket.company;
    document.getElementById("modal-user").textContent = ticket.email;
    document.getElementById("modal-description").textContent = ticket.description;

    // Comparisons panel
    const normalBlock = document.getElementById("modal-normal-block");
    if (ticket.originalText && ticket.originalText !== ticket.description) {
        normalBlock.style.display = "block";
        document.getElementById("modal-text-original").textContent = ticket.originalText;
        document.getElementById("modal-text-normalized").textContent = ticket.normalizedText;
    } else {
        normalBlock.style.display = "none";
    }

    // OCR/logs file check
    const ocrBlock = document.getElementById("modal-ocr-block");
    if (ticket.originalText && (ticket.originalText.includes("STOP:") || ticket.originalText.includes("Log Info"))) {
        ocrBlock.style.display = "block";
        document.getElementById("modal-ocr-text").textContent = ticket.originalText;
    } else {
        ocrBlock.style.display = "none";
    }

    // AI Tag details
    document.getElementById("modal-tag-os").textContent = ticket.operating_system || "Unknown";
    document.getElementById("modal-tag-device").textContent = ticket.device || "Unknown";
    document.getElementById("modal-tag-app").textContent = ticket.application || "Unknown";
    document.getElementById("modal-tag-code").textContent = ticket.error_code || "None";
    document.getElementById("modal-tag-lang").textContent = ticket.language || "English";

    // Progress bar confidence
    const confVal = Math.round(ticket.confidence);
    document.getElementById("modal-confidence").textContent = `${confVal}%`;
    document.getElementById("modal-confidence-bar").style.width = `${confVal}%`;

    // KB matching details
    const isMatched = ticket.kb_article_id && ticket.kb_article_id !== 'KB-N/A';
    document.getElementById("modal-kb-id").textContent = isMatched ? ticket.kb_article_id : 'Search Complete';
    document.getElementById("modal-kb-score").textContent = isMatched ? `${confVal + 3}% Similarity` : '0% Match';

    // Solution steps
    const solContainer = document.getElementById("modal-resolution-content");
    const solTitle = document.getElementById("solution-header-title");
    
    if (ticket.status === 'Escalated' && ticket.solution.includes("*Ticket Escalated")) {
        solTitle.textContent = "Engineer Resolution (Escalated)";
    } else {
        solTitle.textContent = "AI Suggested Resolution";
    }
    solContainer.innerHTML = formatMarkdownLike(ticket.solution);

    // Feedback actions
    const feedbackBlock = document.getElementById("modal-feedback-container");
    if (ticket.status === 'Resolved') {
        feedbackBlock.style.display = "block";
    } else {
        feedbackBlock.style.display = "none";
    }

    document.getElementById("inspector-modal").style.display = "flex";
}

// Send thumbs up/down feedback
async function submitFeedback(accepted) {
    if (!selectedTicket) return;

    const updateDoc = {
        status: accepted ? "Resolved" : "Escalated"
    };

    try {
        const response = await fetch(`/api/tickets/${selectedTicket.ticket_id || selectedTicket._id}`, {
            method: 'PATCH',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(updateDoc)
        });

        if (!response.ok) throw new Error("Feedback request failed");
        const updated = await response.json();

        // Refresh lists and state
        fetchTickets();
        fetchAnalytics();
        openTicketInspector(updated);
        addToast(accepted ? "Solution accepted successfully" : "Ticket escalated to engineer");
    } catch (err) {
        addToast(err.message, "error");
    }
}

// Toast notifier helper
function addToast(message, type = 'success') {
    const container = document.getElementById("toasts-container");
    const toast = document.createElement("div");
    toast.className = "toast";
    
    const dotClass = type === 'error' ? 'toast-dot error' : 'toast-dot';
    toast.innerHTML = `
        <span class="${dotClass}"></span>
        <span>${escapeHTML(message)}</span>
    `;

    container.appendChild(toast);
    setTimeout(() => {
        toast.style.opacity = "0";
        setTimeout(() => toast.remove(), 250);
    }, 3500);
}

// HTML Escaper
function escapeHTML(str) {
    return str.replace(/[&<>'"]/g, 
        tag => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', "'": '&#39;', '"': '&quot;' }[tag] || tag)
    );
}

// Format bold/code
function formatMarkdownLike(text) {
    let html = escapeHTML(text);
    html = html.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    html = html.replace(/`(.*?)`/g, '<code class="code-inline" style="background: rgba(0,0,0,0.05); padding: 2px 6px; border-radius: 4px; font-family: monospace;">$1</code>');
    html = html.replace(/\n/g, '<br>');
    return `<p>${html}</p>`;
}

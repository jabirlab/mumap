/* ==========================================================================
   MUMAP — MUMBAI URBAN MICROBIOME ATLAS PROJECT
   GLOBAL CLIENT-SIDE UTILITY SCRIPT
   ========================================================================== */

document.addEventListener("DOMContentLoaded", () => {
    initNavigation();
    initMobileMenu();
    initTimestampBadge();
    initFooter();
});

/**
 * Automatically highlights the active page in the navigation bar.
 */
function initNavigation() {
    const currentPath = window.location.pathname;
    const navLinks = document.querySelectorAll(".nav-links .nav-item");
    const drawerLinks = document.querySelectorAll(".nav-drawer .nav-drawer-link");
    
    let matched = false;
    navLinks.forEach(item => {
        const link = item.querySelector("a");
        if (!link) return;
        
        const href = link.getAttribute("href");
        // Check if current path ends with href (e.g. index.html, resistance.html)
        if (currentPath.endsWith(href) || (currentPath.endsWith("/") && href === "index.html")) {
            item.classList.add("active");
            matched = true;
        } else {
            item.classList.remove("active");
        }
    });

    // Fallback: If no pages matched, default to index.html (Map page)
    if (!matched && navLinks.length > 0) {
        navLinks[0].classList.add("active");
    }

    // Sync active state for mobile drawer links
    drawerLinks.forEach(link => {
        const href = link.getAttribute("href");
        if (currentPath.endsWith(href) || (currentPath.endsWith("/") && href === "index.html") || (!matched && href === "index.html")) {
            link.classList.add("active");
        } else {
            link.classList.remove("active");
        }
    });
}

/**
 * Initializes the mobile hamburger menu toggle.
 */
function initMobileMenu() {
    const hamburger = document.getElementById('nav-hamburger');
    const drawer = document.getElementById('nav-drawer');
    const backdrop = document.getElementById('nav-backdrop');

    if (hamburger && drawer && backdrop) {
        function toggleMobileMenu() {
            hamburger.classList.toggle('active');
            drawer.classList.toggle('active');
            backdrop.classList.toggle('active');
            
            if (drawer.classList.contains('active')) {
                document.body.style.overflow = 'hidden'; // Prevent background scrolling
            } else {
                document.body.style.overflow = '';
            }
        }

        hamburger.addEventListener('click', toggleMobileMenu);
        backdrop.addEventListener('click', toggleMobileMenu);

        const drawerLinks = drawer.querySelectorAll('.nav-drawer-link');
        drawerLinks.forEach(link => {
            link.addEventListener('click', toggleMobileMenu);
        });
    }
}

/**
 * Fetches JSON metadata and populates the global header timestamp badge.
 */
async function initTimestampBadge() {
    const badgeTime = document.getElementById("badge-timestamp");
    if (!badgeTime) return;
    
    try {
        const response = await fetch("data/amr_results.json");
        if (response.ok) {
            const data = await response.json();
            if (data.metadata && data.metadata.last_updated) {
                badgeTime.textContent = data.metadata.last_updated;
                return;
            }
        }
    } catch (e) {
        console.warn("Could not load amr_results.json for timestamp badge, trying curves.json", e);
    }
    
    // Try curves.json fallback
    try {
        const response = await fetch("data/curves.json");
        if (response.ok) {
            const data = await response.json();
            if (data.metadata && data.metadata.last_updated) {
                badgeTime.textContent = data.metadata.last_updated;
                return;
            }
        }
    } catch (e) {
        console.error("Failed to load timestamp badge data.", e);
        badgeTime.textContent = "Offline / No Data";
    }
}

/**
 * Shows a global loading overlay on the page.
 */
function showLoading(containerId) {
    const container = document.getElementById(containerId) || document.body;
    
    // Remove existing if any
    const existing = container.querySelector(".loading-overlay");
    if (existing) existing.remove();
    
    const overlay = document.createElement("div");
    overlay.className = "loading-overlay";
    overlay.style.position = "absolute";
    overlay.style.top = "0";
    overlay.style.left = "0";
    overlay.style.width = "100%";
    overlay.style.height = "100%";
    overlay.style.backgroundColor = "rgba(10, 15, 30, 0.75)";
    overlay.style.display = "flex";
    overlay.style.flexDirection = "column";
    overlay.style.justifyContent = "center";
    overlay.style.alignItems = "center";
    overlay.style.zIndex = "9999";
    overlay.style.borderRadius = "8px";
    overlay.style.gap = "1rem";
    
    const spinner = document.createElement("div");
    spinner.className = "spinner";
    spinner.style.width = "40px";
    spinner.style.height = "40px";
    spinner.style.border = "4px solid rgba(0, 212, 255, 0.1)";
    spinner.style.borderTop = "4px solid #00d4ff";
    spinner.style.borderRadius = "50%";
    spinner.style.animation = "spin 1s linear infinite";
    
    const text = document.createElement("div");
    text.textContent = "Loading Microbiome Data...";
    text.style.fontFamily = "'DM Mono', monospace";
    text.style.fontSize = "0.9rem";
    text.style.color = "#00d4ff";
    
    // Add animation style if not already exists in document
    if (!document.getElementById("spin-animation-style")) {
        const style = document.createElement("style");
        style.id = "spin-animation-style";
        style.textContent = `
            @keyframes spin {
                0% { transform: rotate(0deg); }
                100% { transform: rotate(360deg); }
            }
        `;
        document.head.appendChild(style);
    }
    
    overlay.appendChild(spinner);
    overlay.appendChild(text);
    container.appendChild(overlay);
}

/**
 * Hides the loading overlay from the container.
 */
function hideLoading(containerId) {
    const container = document.getElementById(containerId) || document.body;
    const overlay = container.querySelector(".loading-overlay");
    if (overlay) {
        overlay.remove();
    }
}

/**
 * Triggers a download of CSV data in the browser.
 * @param {Array<string>} headers - Table header columns
 * @param {Array<Array<string>>} rows - Table data rows
 * @param {string} filename - Downloaded file name
 */
function downloadCSV(headers, rows, filename) {
    let csvContent = "";
    
    // Join headers
    csvContent += headers.map(h => `"${h.replace(/"/g, '""')}"`).join(",") + "\n";
    
    // Join rows
    rows.forEach(row => {
        const rowStr = row.map(cell => {
            const strVal = cell === null || cell === undefined ? "" : String(cell);
            return `"${strVal.replace(/"/g, '""')}"`;
        }).join(",");
        csvContent += rowStr + "\n";
    });
    
    // Download trigger
    const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });
    const link = document.createElement("a");
    if (link.download !== undefined) {
        const url = URL.createObjectURL(blob);
        link.setAttribute("href", url);
        link.setAttribute("download", filename);
        link.style.visibility = "hidden";
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
    }
}

/**
 * Beautiful floating notification panel display.
 * @param {string} message - Notification text
 * @param {string} type - One of 'success', 'error', 'info', 'warning' (default: 'info')
 */
function showNotification(message, type = 'info') {
    const colorMap = {
        success: { bg: '#00ff9d', shadow: 'rgba(0, 255, 157, 0.4)', icon: '&#10004;' },
        error:   { bg: '#ff4d6d', shadow: 'rgba(255, 77, 109, 0.4)', icon: '&#9888;' },
        info:    { bg: '#00d4ff', shadow: 'rgba(0, 212, 255, 0.4)', icon: '&#8505;' },
        warning: { bg: '#ffb347', shadow: 'rgba(255, 179, 71, 0.4)', icon: '&#9888;' }
    };
    const scheme = colorMap[type] || colorMap.info;

    const notification = document.createElement("div");
    notification.style.position = "fixed";
    notification.style.bottom = "20px";
    notification.style.left = "20px";
    notification.style.backgroundColor = scheme.bg;
    notification.style.color = "#0a0f1e";
    notification.style.padding = "0.8rem 1.5rem";
    notification.style.borderRadius = "6px";
    notification.style.boxShadow = `0 4px 20px ${scheme.shadow}`;
    notification.style.zIndex = "99999";
    notification.style.fontWeight = "600";
    notification.style.fontFamily = "Sora, sans-serif";
    notification.style.display = "flex";
    notification.style.alignItems = "center";
    notification.style.gap = "0.8rem";
    notification.style.animation = "slideIn 0.3s cubic-bezier(0.4, 0, 0.2, 1)";
    
    const icon = document.createElement("span");
    icon.innerHTML = scheme.icon;
    icon.style.fontSize = "1.2rem";
    
    const text = document.createElement("span");
    text.textContent = message;
    
    const closeBtn = document.createElement("span");
    closeBtn.innerHTML = "&times;";
    closeBtn.style.cursor = "pointer";
    closeBtn.style.fontSize = "1.2rem";
    closeBtn.style.marginLeft = "1rem";
    closeBtn.onclick = () => notification.remove();
    
    notification.appendChild(icon);
    notification.appendChild(text);
    notification.appendChild(closeBtn);
    
    document.body.appendChild(notification);
    
    // SlideIn animation keyframe
    if (!document.getElementById("slide-in-style")) {
        const style = document.createElement("style");
        style.id = "slide-in-style";
        style.textContent = `
            @keyframes slideIn {
                0% { transform: translateX(-100%); opacity: 0; }
                100% { transform: translateX(0); opacity: 1; }
            }
        `;
        document.head.appendChild(style);
    }
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        if (notification.parentNode) {
            notification.remove();
        }
    }, 5000);
}

/**
 * Enhanced notification with type support.
 * Types: 'info' (default blue), 'success' (green), 'warning' (amber), 'error' (red)
 */
function showNotification(message, type = 'info') {
    const colorMap = {
        success: { bg: '#00ff9d', icon: '✓' },
        error: { bg: '#ff4d6d', icon: '⚠' },
        warning: { bg: '#ffb347', icon: '⚡' },
        info: { bg: '#00d4ff', icon: 'ℹ' }
    };
    const config = colorMap[type] || colorMap.info;

    const notification = document.createElement("div");
    notification.className = "toast-notification";
    notification.style.cssText = `
        position: fixed; bottom: 20px; left: 20px;
        background-color: ${config.bg}; color: #0a0f1e;
        padding: 0.8rem 1.5rem; border-radius: 8px;
        box-shadow: 0 4px 20px ${config.bg}66;
        z-index: 99999; font-weight: 600;
        font-family: 'Sora', sans-serif;
        display: flex; align-items: center; gap: 0.8rem;
        animation: toastSlideIn 0.35s cubic-bezier(0.4, 0, 0.2, 1);
        backdrop-filter: blur(8px);
    `;

    notification.innerHTML = `
        <span style="font-size: 1.2rem;">${config.icon}</span>
        <span>${message}</span>
        <span style="cursor: pointer; font-size: 1.2rem; margin-left: 1rem; opacity: 0.7;" onclick="this.parentElement.remove()">×</span>
    `;

    // Add animation if not already present
    if (!document.getElementById("toast-animation-style")) {
        const style = document.createElement("style");
        style.id = "toast-animation-style";
        style.textContent = `
            @keyframes toastSlideIn {
                0% { transform: translateX(-100%); opacity: 0; }
                100% { transform: translateX(0); opacity: 1; }
            }
            @keyframes toastFadeOut {
                0% { opacity: 1; transform: translateX(0); }
                100% { opacity: 0; transform: translateX(-50px); }
            }
        `;
        document.head.appendChild(style);
    }

    document.body.appendChild(notification);

    setTimeout(() => {
        if (notification.parentNode) {
            notification.style.animation = "toastFadeOut 0.3s ease forwards";
            setTimeout(() => notification.remove(), 300);
        }
    }, 4500);
}

/** Shorthand for success notifications */
function showSuccessNotification(message) {
    showNotification(message, 'success');
}

/** Shorthand for error notifications */
function showErrorNotification(message) {
    showNotification(message, 'error');
}

/**
 * Centralized Markdown formatter for AI chat responses.
 * Used by all pages with the chat widget.
 */
function formatMarkdown(text) {
    let html = text;

    // Headers (must be processed in order: ### before ## before #)
    html = html.replace(/^### (.*$)/gim, '<h4 style="margin: 0.8rem 0 0.4rem 0; font-size: 0.95rem; font-weight: 700; color: var(--accent-blue);">$1</h4>');
    html = html.replace(/^## (.*$)/gim, '<h3 style="margin: 1rem 0 0.5rem 0; font-size: 1.1rem; font-weight: 700; color: var(--accent-blue);">$1</h3>');
    html = html.replace(/^# (.*$)/gim, '<h2 style="margin: 1.2rem 0 0.6rem 0; font-size: 1.2rem; font-weight: 800; border-bottom: 1px solid var(--border-color); padding-bottom: 0.2rem;">$1</h2>');

    // Bold
    html = html.replace(/\*\*(.*?)\*\*/g, '<strong style="color: var(--text-primary);">$1</strong>');

    // Italic (single asterisks — after bold is processed)
    html = html.replace(/\*(.*?)\*/g, '<em style="color: var(--accent-purple);">$1</em>');

    // Display math ($$...$$)
    html = html.replace(/\$\$(.*?)\$\$/g, '<code style="font-family: var(--font-mono); display: block; text-align: center; margin: 0.5rem 0; color: var(--accent-purple);">$1</code>');

    // Inline math ($...$)
    html = html.replace(/\$(.*?)\$/g, '<code style="font-family: var(--font-mono); color: var(--accent-purple);">$1</code>');

    // Lists
    html = html.replace(/^\s*-\s+(.*$)/gim, '<li style="margin-left: 1.2rem; margin-bottom: 0.2rem; list-style-type: square;">$1</li>');

    // Inline code
    html = html.replace(/`(.*?)`/g, '<code style="font-family: var(--font-mono); background-color: rgba(255,255,255,0.06); padding: 0.1rem 0.3rem; border-radius: 3px; font-size: 0.8rem; color: var(--accent-blue);">$1</code>');

    // Linebreaks
    html = html.replace(/\n/g, '<br>');

    return html;
}

/**
 * Injects a styled footer at the end of the document body.
 * Called on DOMContentLoaded from initFooter().
 */
function initFooter() {
    // Don't add footer to map page (full-height layout)
    const currentPage = window.location.pathname;
    if (currentPage.endsWith('index.html') || currentPage.endsWith('/')) return;

    const footer = document.createElement('footer');
    footer.className = 'site-footer';
    footer.innerHTML = `
        <div class="footer-content">
            <div class="footer-brand">
                <div class="brand-dot" style="width: 8px; height: 8px;"></div>
                <span style="font-family: var(--font-mono); font-weight: 700; letter-spacing: 2px; font-size: 0.9rem;">MUMAP</span>
            </div>
            <div class="footer-info">
                <span>Mumbai Urban Microbiome Atlas Project</span>
                <span class="footer-separator">|</span>
                <span>BSc Microbiology Special Honours Project</span>
                <span class="footer-separator">|</span>
                <span>Jabir Hussain — KC College, HSNC University</span>
            </div>
            <div class="footer-links">
                <a href="https://github.com/jabir-hussain/mumap" target="_blank" rel="noopener" style="color: var(--accent-blue); text-decoration: none; font-size: 0.75rem;">
                    GitHub Repository ↗
                </a>
                <span class="footer-separator">|</span>
                <a href="submit.html" style="color: var(--accent-green); text-decoration: none; font-size: 0.75rem;">
                    Contribute Data ↗
                </a>
            </div>
        </div>
    `;

    // Insert before the chat widget or at end of body
    const chatWidget = document.querySelector('.chat-widget');
    if (chatWidget) {
        document.body.insertBefore(footer, chatWidget);
    } else {
        document.body.appendChild(footer);
    }
}


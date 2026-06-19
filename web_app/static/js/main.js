// Theme Management
let currentTheme = localStorage.getItem('theme') || 'dark';

function initTheme() {
    document.body.classList.toggle('light-theme', currentTheme === 'light');
    updateThemeButton();
}

function toggleTheme() {
    currentTheme = currentTheme === 'dark' ? 'light' : 'dark';
    localStorage.setItem('theme', currentTheme);
    document.body.classList.toggle('light-theme', currentTheme === 'light');
    updateThemeButton();
}

function updateThemeButton() {
    const btn = document.getElementById('themeToggle');
    if (btn) {
        btn.textContent = currentTheme === 'dark' ? '☀️ Light' : '🌙 Dark';
    }
}

// Camera Management
let stream = null;

async function startCamera() {
    try {
        const constraints = { 
            video: { 
                width: { ideal: 640 },
                height: { ideal: 640 },
                facingMode: 'user'
            } 
        };
        
        stream = await navigator.mediaDevices.getUserMedia(constraints);
        const video = document.getElementById('cameraFeed');
        
        if (video) {
            video.srcObject = stream;
            await video.play();
            
            const errorDiv = document.getElementById('cameraError');
            if (errorDiv) errorDiv.style.display = 'none';
        }
    } catch (err) {
        console.error('Camera error:', err);
        const errorDiv = document.getElementById('cameraError');
        if (errorDiv) {
            errorDiv.style.display = 'block';
            errorDiv.innerHTML = `<p>📷 Camera Error</p><p style="font-size: 12px;">${err.message}</p>`;
        }
    }
}

function stopCamera() {
    if (stream) {
        stream.getTracks().forEach(track => track.stop());
    }
}

// API Calls
async function apiCall(endpoint, method = 'GET', data = null) {
    const options = {
        method,
        headers: { 'Content-Type': 'application/json' }
    };
    
    if (data && method !== 'GET') {
        options.body = JSON.stringify(data);
    }
    
    const response = await fetch(endpoint, options);
    return await response.json();
}

async function uploadFile(endpoint, formData) {
    const response = await fetch(endpoint, {
        method: 'POST',
        body: formData
    });
    return await response.json();
}

// Loading Overlay
function showLoading(message = 'Please wait...') {
    const overlay = document.createElement('div');
    overlay.className = 'loading';
    overlay.id = 'loadingOverlay';
    overlay.innerHTML = `
        <div style="text-align: center;">
            <div class="spinner"></div>
            <h2 style="color: white; margin-top: 20px;">⏳ ${message}</h2>
        </div>
    `;
    document.body.appendChild(overlay);
}

function hideLoading() {
    const overlay = document.getElementById('loadingOverlay');
    if (overlay) overlay.remove();
}

// Notifications
function showNotification(message, type = 'info') {
    const colors = {
        success: '#10b981',
        error: '#ef4444',
        warning: '#f59e0b',
        info: '#6366f1'
    };
    
    const notification = document.createElement('div');
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: ${colors[type]};
        color: white;
        padding: 20px 30px;
        border-radius: 10px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.3);
        z-index: 10000;
    `;
    notification.textContent = message;
    document.body.appendChild(notification);
    
    setTimeout(() => notification.remove(), 3000);
}

// Progress Bar
function updateProgress(step, totalSteps = 7) {
    const percentage = (step / totalSteps) * 100;
    const progressFill = document.getElementById('progressFill');
    if (progressFill) {
        progressFill.style.width = percentage + '%';
    }
    
    const steps = document.querySelectorAll('.progress-step');
    steps.forEach((stepEl, index) => {
        stepEl.classList.toggle('active', index === step);
    });
}

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    initTheme();
    const themeBtn = document.getElementById('themeToggle');
    if (themeBtn) themeBtn.addEventListener('click', toggleTheme);
});

// Export
window.kycApp = {
    toggleTheme,
    startCamera,
    stopCamera,
    apiCall,
    uploadFile,
    showLoading,
    hideLoading,
    showNotification,
    updateProgress
};

const API_BASE = '/api';
let token = localStorage.getItem('token');
let currentUser = null;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    mermaid.initialize({ startOnLoad: false, theme: 'default' });
    
    if (token) {
        loadUser();
    } else {
        showAuthModal();
    }
    
    setupEventListeners();
});

function setupEventListeners() {
    document.getElementById('generate-btn').addEventListener('click', generateDiagram);
    document.getElementById('logout-btn').addEventListener('click', logout);
    document.getElementById('buy-credits-btn').addEventListener('click', showPaymentModal);
    document.getElementById('auth-form').addEventListener('submit', handleAuth);
    document.getElementById('toggle-link').addEventListener('click', toggleAuthMode);
    
    // Export buttons
    document.getElementById('export-png').addEventListener('click', () => exportDiagram('png'));
    document.getElementById('export-svg').addEventListener('click', () => exportDiagram('svg'));
    document.getElementById('export-json').addEventListener('click', () => exportDiagram('json'));
}

// Auth
function showAuthModal() {
    document.getElementById('auth-modal').style.display = 'flex';
}

function hideAuthModal() {
    document.getElementById('auth-modal').style.display = 'none';
}

function toggleAuthMode(e) {
    e.preventDefault();
    const isLogin = document.getElementById('auth-title').textContent === 'Login';
    
    document.getElementById('auth-title').textContent = isLogin ? 'Register' : 'Login';
    document.getElementById('name-input').classList.toggle('hidden');
    document.getElementById('phone-input').classList.toggle('hidden');
    document.getElementById('toggle-text').textContent = isLogin ? 'Already have an account?' : "Don't have an account?";
    document.getElementById('toggle-link').textContent = isLogin ? 'Login' : 'Register';
}

async function handleAuth(e) {
    e.preventDefault();
    const isLogin = document.getElementById('auth-title').textContent === 'Login';
    
    const data = {
        email: document.getElementById('email-input').value,
        password: document.getElementById('password-input').value
    };
    
    if (!isLogin) {
        data.name = document.getElementById('name-input').value;
        data.phone = document.getElementById('phone-input').value;
    }
    
    try {
        const endpoint = isLogin ? '/auth/login' : '/auth/register';
        const response = await fetch(API_BASE + endpoint, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        
        const result = await response.json();
        
        if (response.ok) {
            token = result.token;
            localStorage.setItem('token', token);
            currentUser = result.user;
            updateUI();
            hideAuthModal();
            loadHistory();
        } else {
            alert(result.detail || 'Authentication failed');
        }
    } catch (error) {
        alert('Error: ' + error.message);
    }
}

async function loadUser() {
    try {
        const response = await fetch(API_BASE + '/auth/me', {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        
        if (response.ok) {
            currentUser = await response.json();
            updateUI();
            loadHistory();
        } else {
            console.error('Failed to load user:', response.status);
            logout();
        }
    } catch (error) {
        console.error('Error loading user:', error);
        logout();
    }
}

function logout() {
    token = null;
    currentUser = null;
    localStorage.removeItem('token');
    showAuthModal();
}

function updateUI() {
    if (currentUser) {
        document.getElementById('credits-display').textContent = `Credits: ${currentUser.credits}`;
    }
}

// Diagram Generation
async function generateDiagram() {
    const prompt = document.getElementById('prompt-input').value.trim();
    const orientation = document.getElementById('orientation-select').value;
    
    if (!prompt) {
        alert('Please enter a prompt');
        return;
    }
    
    const btn = document.getElementById('generate-btn');
    btn.disabled = true;
    btn.textContent = 'Generating...';
    
    try {
        const response = await fetch(API_BASE + '/diagrams/generate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({ prompt, orientation })
        });
        
        const result = await response.json();
        
        if (response.ok) {
            displayDiagram(result.mermaid_code);
            currentUser.credits = result.credits_remaining;
            updateUI();
            loadHistory();
        } else {
            alert(result.detail || 'Generation failed');
        }
    } catch (error) {
        alert('Error: ' + error.message);
    } finally {
        btn.disabled = false;
        btn.textContent = 'Generate Diagram';
    }
}

async function displayDiagram(mermaidCode) {
    const container = document.getElementById('mermaid-container');
    container.innerHTML = mermaidCode;
    
    try {
        await mermaid.run({ nodes: [container] });
        document.getElementById('diagram-output').classList.remove('hidden');
    } catch (error) {
        container.innerHTML = `<pre>${mermaidCode}</pre>`;
    }
}

// History
async function loadHistory() {
    try {
        const response = await fetch(API_BASE + '/diagrams/history', {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        
        if (response.ok) {
            const history = await response.json();
            displayHistory(history);
        }
    } catch (error) {
        console.error('Failed to load history:', error);
    }
}

function displayHistory(history) {
    const container = document.getElementById('history-list');
    
    if (history.length === 0) {
        container.innerHTML = '<p>No diagrams yet</p>';
        return;
    }
    
    container.innerHTML = history.map(item => `
        <div class="history-item" onclick="loadDiagram(${item.id})">
            <strong>${item.prompt.substring(0, 60)}...</strong>
            <p>${new Date(item.timestamp).toLocaleString()}</p>
        </div>
    `).join('');
    
    document.getElementById('history-section').classList.remove('hidden');
}

async function loadDiagram(id) {
    try {
        const response = await fetch(API_BASE + `/diagrams/${id}`, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        
        if (response.ok) {
            const diagram = await response.json();
            document.getElementById('prompt-input').value = diagram.prompt;
            displayDiagram(diagram.mermaid_code);
        }
    } catch (error) {
        alert('Failed to load diagram');
    }
}

// Export
function exportDiagram(format) {
    const svg = document.querySelector('#mermaid-container svg');
    
    if (!svg) {
        alert('No diagram to export');
        return;
    }
    
    if (format === 'svg') {
        const svgData = new XMLSerializer().serializeToString(svg);
        downloadFile(svgData, 'diagram.svg', 'image/svg+xml');
    } else if (format === 'png') {
        const canvas = document.createElement('canvas');
        const ctx = canvas.getContext('2d');
        const img = new Image();
        
        img.onload = () => {
            canvas.width = img.width;
            canvas.height = img.height;
            ctx.drawImage(img, 0, 0);
            canvas.toBlob(blob => {
                downloadFile(blob, 'diagram.png', 'image/png');
            });
        };
        
        const svgData = new XMLSerializer().serializeToString(svg);
        img.src = 'data:image/svg+xml;base64,' + btoa(svgData);
    } else if (format === 'json') {
        const mermaidCode = document.getElementById('mermaid-container').textContent;
        downloadFile(JSON.stringify({ mermaid: mermaidCode }, null, 2), 'diagram.json', 'application/json');
    }
}

function downloadFile(data, filename, type) {
    const blob = data instanceof Blob ? data : new Blob([data], { type });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
}

// Payment Modal
function showPaymentModal() {
    document.getElementById('payment-modal').classList.remove('hidden');
}

document.querySelector('.close').addEventListener('click', () => {
    document.getElementById('payment-modal').classList.add('hidden');
});

document.querySelectorAll('.pack button').forEach(btn => {
    btn.addEventListener('click', (e) => {
        const packId = e.target.closest('.pack').dataset.pack;
        alert('Payment integration coming soon! Pack: ' + packId);
    });
});

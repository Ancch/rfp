const API_BASE = 'http://localhost:8000'; // change if deployed

// Store token
let token = localStorage.getItem('token');
let username = localStorage.getItem('username');

// Redirect if on index and already logged in
if (window.location.pathname.includes('index.html') && token) {
    window.location.href = 'dashboard.html';
}

// Login/Signup logic (index.html)
if (document.getElementById('loginForm')) {
    document.getElementById('loginForm').addEventListener('submit', async (e) => {
        e.preventDefault();
        const username = document.getElementById('username').value;
        const password = document.getElementById('password').value;
        const res = await fetch(`${API_BASE}/auth/signin`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({username, password})
        });
        const data = await res.json();
        if (res.ok) {
            localStorage.setItem('token', data.token);
            localStorage.setItem('username', data.username);
            window.location.href = 'dashboard.html';
        } else {
            document.getElementById('message').innerText = data.detail || 'Error';
        }
    });

    document.getElementById('signupBtn').addEventListener('click', async () => {
        const username = document.getElementById('username').value;
        const password = document.getElementById('password').value;
        const res = await fetch(`${API_BASE}/auth/signup`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({username, password})
        });
        const data = await res.json();
        if (res.ok) {
            localStorage.setItem('token', data.token);
            localStorage.setItem('username', data.username);
            window.location.href = 'dashboard.html';
        } else {
            document.getElementById('message').innerText = data.detail || 'Error';
        }
    });
}

// Dashboard logic
if (document.getElementById('usernameDisplay')) {
    if (!token) window.location.href = 'index.html';

    document.getElementById('usernameDisplay').innerText = username;

    document.getElementById('logoutBtn').addEventListener('click', () => {
        localStorage.clear();
        window.location.href = 'index.html';
    });

    // Upload RFP
    document.getElementById('uploadForm').addEventListener('submit', async (e) => {
        e.preventDefault();
        const file = document.getElementById('rfpFile').files[0];
        const formData = new FormData();
        formData.append('file', file);
        const res = await fetch(`${API_BASE}/rfp/upload`, {
            method: 'POST',
            headers: {'Authorization': `Bearer ${token}`},
            body: formData
        });
        const data = await res.json();
        document.getElementById('uploadStatus').innerText = data.message || 'Uploaded';
        loadRFPs();
    });

    // Load RFPs
    async function loadRFPs() {
        const res = await fetch(`${API_BASE}/rfp/list`, {
            headers: {'Authorization': `Bearer ${token}`}
        });
        const rfps = await res.json();
        const list = document.getElementById('rfpList');
        list.innerHTML = '';
        const select = document.getElementById('rfpSelect');
        select.innerHTML = '<option value="">Select RFP</option>';
        rfps.forEach(r => {
            list.innerHTML += `<li>${r.filename} (${r.status}) - ${r.uploaded_at}</li>`;
            select.innerHTML += `<option value="${r.id}">${r.filename}</option>`;
        });
    }
    loadRFPs();

    // Generate proposal
    document.getElementById('generateBtn').addEventListener('click', async () => {
        const rfpId = document.getElementById('rfpSelect').value;
        if (!rfpId) return alert('Select an RFP');
        const res = await fetch(`${API_BASE}/proposal/generate`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({rfp_id: rfpId})
        });
        const data = await res.json();
        if (res.ok) {
            document.getElementById('proposalOutput').innerHTML = `<pre>${data.content}</pre>`;
        } else {
            alert(data.detail || 'Error');
        }
    });
}
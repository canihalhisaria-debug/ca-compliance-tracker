const API = '/api';
const complianceTypes = ['GST', 'ITR', 'TDS', 'ROC'];
const statuses = ['Pending', 'Completed', 'Overdue', 'Not Applicable'];

const token = localStorage.getItem('authToken');

async function apiFetch(path, options = {}) {
  const headers = options.headers || {};
  if (token || localStorage.getItem('authToken')) {
    headers.Authorization = `Bearer ${localStorage.getItem('authToken')}`;
  }
  if (!(options.body instanceof FormData)) headers['Content-Type'] = 'application/json';
  const response = await fetch(`${API}${path}`, { ...options, headers });
  if (response.status === 401) {
    localStorage.removeItem('authToken');
    if (!location.pathname.endsWith('/')) location.href = '/';
    throw new Error('Unauthorized');
  }
  return response;
}

async function initLoginPage() {
  const form = document.getElementById('loginForm');
  if (!form) return;

  if (localStorage.getItem('authToken')) {
    location.href = '/dashboard';
  }

  const errorNode = document.getElementById('loginError');
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    errorNode.textContent = '';
    const payload = Object.fromEntries(new FormData(form).entries());
    const resp = await fetch(`${API}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });

    if (!resp.ok) {
      errorNode.textContent = 'Invalid username or password';
      return;
    }

    const data = await resp.json();
    localStorage.setItem('authToken', data.access_token);
    localStorage.setItem('username', data.username);
    localStorage.setItem('role', data.role);
    location.href = '/dashboard';
  });
}

async function initDashboard() {
  const tableBody = document.getElementById('tableBody');
  if (!tableBody) return;
  if (!localStorage.getItem('authToken')) {
    location.href = '/';
    return;
  }

  const state = { search: '', status: '', staff: '', clients: [] };

  const summaryGrid = document.getElementById('summaryGrid');
  const reminderColumns = document.getElementById('reminderColumns');

  function formatComplianceCell(item) {
    if (!item) return '-';
    const statusClass = `status-${item.status}`;
    const dueDate = item.due_date ? `Due: ${item.due_date}` : 'No due date';
    return `<span class="status-chip ${statusClass}">${item.status}</span><br/><small>${dueDate}</small>`;
  }

  async function loadClients() {
    const params = new URLSearchParams();
    if (state.search) params.set('search', state.search);
    if (state.status) params.set('status', state.status);
    if (state.staff) params.set('staff', state.staff);
    const resp = await apiFetch(`/clients?${params.toString()}`);
    state.clients = await resp.json();
    renderTable();
  }

  function renderTable() {
    tableBody.innerHTML = '';
    state.clients.forEach((client) => {
      const tr = document.createElement('tr');
      tr.innerHTML = `
        <td><strong>${client.client_name}</strong><br/><small>${client.trade_name || ''}</small><br/><small>${client.is_active ? 'Active' : 'Inactive'}</small></td>
        <td>${client.mobile || '-'}<br/><small>${client.email || '-'}</small></td>
        <td>${client.assigned_staff || '-'}</td>
        <td>${formatComplianceCell(client.compliances.GST)}</td>
        <td>${formatComplianceCell(client.compliances.ITR)}</td>
        <td>${formatComplianceCell(client.compliances.TDS)}</td>
        <td>${formatComplianceCell(client.compliances.ROC)}</td>
        <td>
          <button class="btn" data-action="edit" data-id="${client.id}">Edit</button>
          <button class="btn btn-danger" data-action="delete" data-id="${client.id}">Delete</button>
        </td>
      `;
      tableBody.appendChild(tr);
    });
  }

  async function loadSummary() {
    const resp = await apiFetch('/dashboard/summary');
    const data = await resp.json();
    summaryGrid.innerHTML = '';
    [
      ['Total Clients', data.total_clients],
      ['GST Pending', data.gst_pending],
      ['ITR Pending', data.itr_pending],
      ['TDS Pending', data.tds_pending],
      ['ROC Pending', data.roc_pending],
      ['Overdue Count', data.overdue_count],
      ['Upcoming Due Dates', data.upcoming_due_dates.length],
    ].forEach(([label, value]) => {
      const card = document.createElement('article');
      card.className = 'summary-card';
      card.innerHTML = `<h3>${label}</h3><p>${value}</p>`;
      summaryGrid.appendChild(card);
    });
  }

  async function loadReminders() {
    const resp = await apiFetch('/reminders');
    const data = await resp.json();

    const renderBucket = (title, items) => `
      <div class="reminder-box">
        <h4>${title}</h4>
        <ul>
          ${
            items.length
              ? items
                  .map(
                    (r) =>
                      `<li><strong>${r.client_name}</strong> - ${r.compliance_type} (${r.due_date})<br/><small>${r.assigned_staff || '-'} · ${r.remarks || ''}</small></li>`
                  )
                  .join('')
              : '<li>No items</li>'
          }
        </ul>
      </div>
    `;

    reminderColumns.innerHTML =
      renderBucket('Overdue', data.overdue) +
      renderBucket('Due in 3 days', data.due_next_3_days) +
      renderBucket('Due in 7 days', data.due_next_7_days);
  }

  const dialog = document.getElementById('clientDialog');
  const clientForm = document.getElementById('clientForm');
  const complianceFields = document.getElementById('complianceFields');

  function buildComplianceInputs(existing = {}) {
    complianceFields.innerHTML = '';
    const grid = document.createElement('div');
    grid.className = 'compliance-grid';

    complianceTypes.forEach((type) => {
      const item = existing[type] || { status: 'Pending', due_date: '', completed_date: '', remarks: '' };
      const card = document.createElement('div');
      card.className = 'compliance-card';
      card.innerHTML = `
        <strong>${type}</strong>
        <label>Status
          <select id="${type}_status">${statuses
            .map((s) => `<option value="${s}" ${item.status === s ? 'selected' : ''}>${s}</option>`)
            .join('')}</select>
        </label>
        <label>Due Date <input type="date" id="${type}_due_date" value="${item.due_date || ''}" /></label>
        <label>Completed Date <input type="date" id="${type}_completed_date" value="${item.completed_date || ''}" /></label>
        <label>Remarks <input id="${type}_remarks" value="${item.remarks || ''}" /></label>
      `;
      grid.appendChild(card);
    });

    complianceFields.appendChild(grid);
  }

  function openForm(client = null) {
    document.getElementById('dialogTitle').textContent = client ? 'Edit Client' : 'Add Client';
    document.getElementById('clientId').value = client?.id || '';
    ['client_name','trade_name','gstin','pan','mobile','email','client_type','assigned_staff','notes'].forEach((id) => {
      document.getElementById(id).value = client?.[id] || '';
    });
    document.getElementById('is_active').value = String(client?.is_active ?? true);
    buildComplianceInputs(client?.compliances || {});
    dialog.showModal();
  }

  function collectFormPayload() {
    const payload = {
      client_name: document.getElementById('client_name').value,
      trade_name: document.getElementById('trade_name').value,
      gstin: document.getElementById('gstin').value,
      pan: document.getElementById('pan').value,
      mobile: document.getElementById('mobile').value,
      email: document.getElementById('email').value,
      client_type: document.getElementById('client_type').value,
      assigned_staff: document.getElementById('assigned_staff').value,
      notes: document.getElementById('notes').value,
      is_active: document.getElementById('is_active').value === 'true',
      compliances: {},
    };

    complianceTypes.forEach((type) => {
      payload.compliances[type] = {
        status: document.getElementById(`${type}_status`).value,
        due_date: document.getElementById(`${type}_due_date`).value || null,
        completed_date: document.getElementById(`${type}_completed_date`).value || null,
        remarks: document.getElementById(`${type}_remarks`).value || null,
      };
    });

    return payload;
  }

  tableBody.addEventListener('click', async (e) => {
    const btn = e.target.closest('button');
    if (!btn) return;
    const id = Number(btn.dataset.id);
    if (btn.dataset.action === 'delete') {
      if (!confirm('Delete this client?')) return;
      await apiFetch(`/clients/${id}`, { method: 'DELETE' });
      await refreshAll();
    }
    if (btn.dataset.action === 'edit') {
      const client = state.clients.find((c) => c.id === id);
      openForm(client);
    }
  });

  clientForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const id = document.getElementById('clientId').value;
    const payload = collectFormPayload();
    if (id) {
      await apiFetch(`/clients/${id}`, { method: 'PUT', body: JSON.stringify(payload) });
    } else {
      await apiFetch('/clients', { method: 'POST', body: JSON.stringify(payload) });
    }
    dialog.close();
    await refreshAll();
  });

  document.getElementById('cancelDialog').addEventListener('click', () => dialog.close());
  document.getElementById('addClientBtn').addEventListener('click', () => openForm());
  document.getElementById('logoutBtn').addEventListener('click', () => {
    localStorage.clear();
    location.href = '/';
  });

  document.getElementById('searchInput').addEventListener('input', async (e) => {
    state.search = e.target.value.trim();
    await loadClients();
  });
  document.getElementById('statusFilter').addEventListener('change', async (e) => {
    state.status = e.target.value;
    await loadClients();
  });
  document.getElementById('staffFilter').addEventListener('input', async (e) => {
    state.staff = e.target.value.trim();
    await loadClients();
  });

  document.getElementById('exportBtn').addEventListener('click', () => {
    const params = new URLSearchParams();
    if (state.search) params.set('search', state.search);
    if (state.status) params.set('status', state.status);
    if (state.staff) params.set('staff', state.staff);
    window.open(`${API}/export/clients.csv?${params.toString()}`, '_blank');
  });

  async function refreshAll() {
    await Promise.all([loadClients(), loadSummary(), loadReminders()]);
  }

  await refreshAll();
}

initLoginPage();
initDashboard();

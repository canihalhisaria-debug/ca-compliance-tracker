const defaultClients = [
  {
    id: crypto.randomUUID(),
    name: 'Apex Manufacturing Pvt Ltd',
    contact: 'apex@example.com',
    gstStatus: 'Pending',
    itrStatus: 'Completed',
    tdsStatus: 'Pending',
    rocStatus: 'Completed',
    reminder: 'GST due on 11th',
  },
  {
    id: crypto.randomUUID(),
    name: 'BlueWave Traders',
    contact: 'bluewave@example.com',
    gstStatus: 'Completed',
    itrStatus: 'Pending',
    tdsStatus: 'Completed',
    rocStatus: 'Pending',
    reminder: 'Collect ITR documents',
  },
  {
    id: crypto.randomUUID(),
    name: 'Crestline Services LLP',
    contact: 'crestline@example.com',
    gstStatus: 'Pending',
    itrStatus: 'Pending',
    tdsStatus: 'Pending',
    rocStatus: 'Pending',
    reminder: 'All filings pending this month',
  },
];

const state = {
  clients: loadClients(),
  searchTerm: '',
  filter: 'all',
};

const tableBody = document.getElementById('tableBody');
const rowTemplate = document.getElementById('rowTemplate');
const searchInput = document.getElementById('searchInput');
const statusFilter = document.getElementById('statusFilter');
const addClientBtn = document.getElementById('addClientBtn');
const exportBtn = document.getElementById('exportBtn');
const summaryGrid = document.getElementById('summaryGrid');
const reminderList = document.getElementById('reminderList');

function loadClients() {
  const cached = localStorage.getItem('complianceClients');
  if (!cached) return [...defaultClients];

  try {
    return JSON.parse(cached);
  } catch {
    return [...defaultClients];
  }
}

function saveClients() {
  localStorage.setItem('complianceClients', JSON.stringify(state.clients));
}

function statusClass(status) {
  return status === 'Completed' ? 'completed' : 'pending';
}

function getFilteredClients() {
  return state.clients.filter((client) => {
    const haystack = `${client.name} ${client.contact} ${client.gstStatus} ${client.itrStatus} ${client.tdsStatus} ${client.rocStatus} ${client.reminder}`.toLowerCase();
    const searchMatch = haystack.includes(state.searchTerm.toLowerCase());

    if (state.filter === 'all') {
      return searchMatch;
    }

    const targetStatus = state.filter === 'pending' ? 'Pending' : 'Completed';
    const hasStatus = ['gstStatus', 'itrStatus', 'tdsStatus', 'rocStatus'].some(
      (field) => client[field] === targetStatus
    );

    return searchMatch && hasStatus;
  });
}

function renderTable() {
  tableBody.innerHTML = '';

  const filteredClients = getFilteredClients();

  filteredClients.forEach((client) => {
    const row = rowTemplate.content.firstElementChild.cloneNode(true);

    row.dataset.id = client.id;

    row.querySelector('[data-field="name"]').textContent = client.name;
    row.querySelector('[data-field="contact"]').textContent = client.contact;
    row.querySelector('[data-field="reminder"]').textContent = client.reminder;

    ['gstStatus', 'itrStatus', 'tdsStatus', 'rocStatus'].forEach((field) => {
      const select = row.querySelector(`[data-field="${field}"]`);
      select.value = client[field];
      select.className = statusClass(client[field]);
    });

    tableBody.appendChild(row);
  });
}

function renderSummary() {
  const total = state.clients.length;
  const pendingTotals = {
    gst: state.clients.filter((c) => c.gstStatus === 'Pending').length,
    itr: state.clients.filter((c) => c.itrStatus === 'Pending').length,
    tds: state.clients.filter((c) => c.tdsStatus === 'Pending').length,
    roc: state.clients.filter((c) => c.rocStatus === 'Pending').length,
  };

  const cards = [
    { title: 'Total Clients', value: total },
    { title: 'GST Pending', value: pendingTotals.gst },
    { title: 'ITR Pending', value: pendingTotals.itr },
    { title: 'TDS Pending', value: pendingTotals.tds },
    { title: 'ROC Pending', value: pendingTotals.roc },
  ];

  summaryGrid.innerHTML = cards
    .map(
      (card) => `
      <article class="summary-card">
        <h3>${card.title}</h3>
        <p>${card.value}</p>
      </article>
    `
    )
    .join('');
}

function renderReminders() {
  const reminders = state.clients
    .filter((client) =>
      ['gstStatus', 'itrStatus', 'tdsStatus', 'rocStatus'].some(
        (field) => client[field] === 'Pending'
      )
    )
    .map((client) => `${client.name}: ${client.reminder || 'Follow up on pending filings'}`);

  reminderList.innerHTML = reminders.length
    ? reminders.map((item) => `<li>${item}</li>`).join('')
    : '<li>No pending reminders 🎉</li>';
}

function render() {
  renderTable();
  renderSummary();
  renderReminders();
}

function updateClient(id, field, value) {
  const client = state.clients.find((item) => item.id === id);
  if (!client) return;

  client[field] = value;
  saveClients();
  renderSummary();
  renderReminders();
}

function addClient() {
  const newClient = {
    id: crypto.randomUUID(),
    name: 'New Client',
    contact: 'client@example.com',
    gstStatus: 'Pending',
    itrStatus: 'Pending',
    tdsStatus: 'Pending',
    rocStatus: 'Pending',
    reminder: 'Set reminder',
  };

  state.clients.unshift(newClient);
  saveClients();
  render();
}

function deleteClient(id) {
  state.clients = state.clients.filter((client) => client.id !== id);
  saveClients();
  render();
}

function toCSV(rows) {
  const headers = ['Client', 'Contact', 'GST Return', 'ITR', 'TDS Filing', 'ROC Filing', 'Reminder'];
  const dataRows = rows.map((client) => [
    client.name,
    client.contact,
    client.gstStatus,
    client.itrStatus,
    client.tdsStatus,
    client.rocStatus,
    client.reminder,
  ]);

  const csvRows = [headers, ...dataRows].map((row) =>
    row.map((cell) => `"${String(cell).replaceAll('"', '""')}"`).join(',')
  );

  return csvRows.join('\n');
}

function exportCSV() {
  const csv = toCSV(getFilteredClients());
  const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');

  link.href = url;
  link.setAttribute('download', 'client-compliance-dashboard.csv');
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
}

searchInput.addEventListener('input', (event) => {
  state.searchTerm = event.target.value;
  renderTable();
});

statusFilter.addEventListener('change', (event) => {
  state.filter = event.target.value;
  renderTable();
});

addClientBtn.addEventListener('click', addClient);
exportBtn.addEventListener('click', exportCSV);

tableBody.addEventListener('change', (event) => {
  const row = event.target.closest('tr');
  if (!row) return;

  const id = row.dataset.id;
  const field = event.target.dataset.field;

  if (field) {
    updateClient(id, field, event.target.value);
  }
});

tableBody.addEventListener('input', (event) => {
  const editableCell = event.target.closest('td[contenteditable="true"]');
  if (!editableCell) return;

  const row = editableCell.closest('tr');
  if (!row) return;

  updateClient(row.dataset.id, editableCell.dataset.field, editableCell.textContent.trim());
});

tableBody.addEventListener('click', (event) => {
  const deleteBtn = event.target.closest('[data-action="delete"]');
  if (!deleteBtn) return;

  const row = deleteBtn.closest('tr');
  if (!row) return;

  deleteClient(row.dataset.id);
});

render();

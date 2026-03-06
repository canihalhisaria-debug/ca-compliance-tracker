# Client Compliance Dashboard

A lightweight web app to manage compliance tracking for clients with:

- Client list
- GST return status
- ITR pending status
- TDS filing status
- ROC filing status
- Reminder dashboard
- Editable table
- Search and filter
- CSV export

## Stack

- HTML
- CSS
- Vanilla JavaScript
- LocalStorage persistence

## Run locally

From the project root, run:

```bash
python3 -m http.server 4173
```

Then open: `http://localhost:4173`

## Project structure

- `index.html` — app layout and table template
- `styles.css` — clean responsive styling
- `app.js` — state management, rendering, editing, filtering, and export logic

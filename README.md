# PropManager

PropManager is a property maintenance workspace prototype for renters, owners, brokers, and maintenance teams. It brings repair requests, property details, technician coordination, preventive care, payments, and activity into role-specific views.

The current project is a frontend demo using local demo data. Its data hooks and API client are organized so a backend can be connected later.

## Run locally

Requirements: Node.js and npm.

```bash
npm install
npm run dev
```

Vite prints the local preview address in the terminal. To create a production build:

```bash
npm run build
```

## Backend configuration

Copy `.env.example` to `.env` when configuring an API. Set `VITE_DATA_MODE=api` and `VITE_API_BASE_URL` to the backend API base URL. Keep real credentials and secrets in `.env`; do not commit that file.

## Main frontend areas

- `src/main.js` — application entry and role-based workspace views
- `src/components/` — shared interface components and icons
- `src/hooks/useData.js` — data access hook for UI components
- `src/services/` — API client and demo/API provider selection
- `src/data/demoData.js` — sample property and maintenance data
- `src/styles.css`, `src/landing.css`, `src/welcome.css` — workspace and landing page styles

## Current status

This is a frontend prototype. Authentication, persistent storage, live payments, and backend API behavior need to be connected to production services.

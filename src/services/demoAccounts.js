// Single source of truth for the one-click demo personas. Credentials are
// intentionally public — they are printed on the sign-in page — and are
// mirrored by DEMO_EMAILS / DEMO_PASSWORDS in backend/app.py.

const LAST_KEY = 'pm-last-demo';

export const DEMO_ACCOUNTS = [
  { email: 'meera.renter@propmanager.demo', password: 'RenterDemo@2026', label: 'Renter dashboard', role: 'Renter' },
  { email: 'rohan.owner@propmanager.demo', password: 'OwnerDemo@2026', label: 'Owner dashboard', role: 'Owner' },
  { email: 'asha.broker@propmanager.demo', password: 'BrokerDemo@2026', label: 'Broker operations', role: 'Broker' },
  { email: 'arjun.renter@propmanager.demo', password: 'RenterDemo@2026', label: 'Second renter', role: 'Renter' },
  { email: 'tara.renter@propmanager.demo', password: 'RenterDemo@2026', label: 'Third renter', role: 'Renter' },
];

export function rememberDemo(email) {
  try { localStorage.setItem(LAST_KEY, email); } catch { /* storage may be disabled */ }
}

export function lastDemoEmail() {
  try {
    const email = localStorage.getItem(LAST_KEY);
    return DEMO_ACCOUNTS.some((account) => account.email === email) ? email : '';
  } catch { return ''; }
}

// Put the most recently used persona first so a repeat sign-in is one click.
export function orderedDemoAccounts() {
  const last = lastDemoEmail();
  return [...DEMO_ACCOUNTS].sort((a, b) => (a.email === last ? -1 : b.email === last ? 1 : 0));
}

export function demoAccountButtons() {
  const last = lastDemoEmail();
  return orderedDemoAccounts().map((account) => {
    const recent = account.email === last;
    return `<button type="button" data-action="demo-login-custom" data-email="${account.email}" data-pass="${account.password}">
      <strong>${account.label}${recent ? ' <i class="demo-recent">LAST USED</i>' : ''}</strong>
      <small>${account.email} · ${account.password}</small>
    </button>`;
  }).join('');
}

import { request, currentUser, login, register, logout } from './apiClient.js';

let cachePromise = null;
let snapshot = { user: null, orgId: null, orgs: [] };
let activeCacheKey = null;
// The workspace (organization) the user picked in the sidebar; empty means "first one".
let activeOrgId = localStorage.getItem('pm-active-org') || '';

const CACHE_PREFIX = 'pm_snapshot_v1_';
const CACHE_TTL_MS = 60_000;

// Per-persona keys keep demo accounts isolated: switching personas never
// shows the previous persona's cached workspace.
const cacheKeyFor = (user) => `${CACHE_PREFIX}${user.id || user.email}_${activeOrgId || 'default'}`;

function readCachedSnapshot(key) {
  try {
    const raw = sessionStorage.getItem(key);
    if (!raw) return null;
    const parsed = JSON.parse(raw);
    if (!parsed?.data || Date.now() - parsed.at > CACHE_TTL_MS) return null;
    return parsed.data;
  } catch { return null; }
}

function writeCachedSnapshot(key, data) {
  try { sessionStorage.setItem(key, JSON.stringify({ at: Date.now(), data })); }
  catch { /* storage may be unavailable or full; loading still works */ }
}

export const auth = {
  currentUser: () => currentUser(),
  login: async (email, password) => {
    cachePromise = null;
    const user = await login(email, password);
    return user;
  },
  register,
  logout: async () => { await logout(); setActiveOrg(''); },
  get user() { return snapshot.user; },
  get orgId() { return snapshot.orgId; },
};

// Always remove the session item without catching errors to ensure cache invalidation works reliably.
// Persist the last API snapshot per browser session to avoid redundant refetches.
export function invalidate() {
  cachePromise = null;
  snapshot = { user: null, orgId: null, orgs: [] };
  // Drop every cached workspace: a write in one can change what another shows.
  try { Object.keys(sessionStorage).filter((key) => key.startsWith(CACHE_PREFIX)).forEach((key) => sessionStorage.removeItem(key)); } catch { /* storage unavailable */ }
  activeCacheKey = null;
}

export function setActiveOrg(id) {
  activeOrgId = String(id || '');
  if (activeOrgId) localStorage.setItem('pm-active-org', activeOrgId);
  else localStorage.removeItem('pm-active-org');
  invalidate();
}

export function activeOrganizationId() { return activeOrgId; }

async function organizationIdForWrite() {
  if (snapshot.orgId) return snapshot.orgId;

  const { organizations = [] } = await request('/orgs');
  const orgId = organizations[0]?.id;
  if (!orgId) throw new Error('Your account is not connected to an organization yet.');

  snapshot = { ...snapshot, orgId, orgs: organizations };
  return orgId;
}

const cityOf = (address = '') => (address.split(',')[1] || address.split(',')[0] || 'India').trim();
const ts = (seconds) => seconds ? new Date(seconds * 1000).toISOString() : null;
const rupees = (paise) => Number(paise || 0) / 100;

async function loadAll() {
  const user = await currentUser();
  if (!user) {
    snapshot = { user: null, orgId: null, orgs: [] };
    return { properties: [], units: [], tenants: [], technicians: [], requests: [], visits: [], preventive: [], notifications: [], activity: [], documents: [], payments: [], meetings: [], leads: [], vendors: [], orgs: [], applications: [], orgDetail: null, shortlists: [], savedSearches: [], analytics: {}, orgAnalytics: {}, commissions: [] };
  }

  // A fresh cached snapshot avoids ~20 remote round trips on refresh/navigation.
  activeCacheKey = cacheKeyFor(user);
  const cached = readCachedSnapshot(activeCacheKey);
  if (cached) {
    snapshot = { user, orgId: cached.orgDetail?.id || null, orgs: cached.orgs || [] };
    return cached;
  }

  // All independent reads run in parallel. Sequential serverless calls would
  // multiply cold-start and Postgres round-trip latency across the page load.
  const safe = (promise, fallback) => promise.catch((error) => {
    console.warn('Optional PropManager API request failed:', error);
    return fallback;
  });
  const [
    propertiesData, applicationsData, ticketsData, commissionsData,
    notificationsData, orgsData, enquiries, shortlists, savedSearches, analyticsData,
  ] = await Promise.all([
    request('/properties'), request('/applications'), request('/tickets?sort=priority'),
    request('/commissions'), request('/notifications?limit=100'),
    safe(request('/orgs'), { organizations: [] }),
    safe(request('/enquiries'), { enquiries: [] }),
    safe(request('/shortlists'), { properties: [] }),
    safe(request('/saved-searches'), { searches: [] }),
    safe(request('/analytics'), {}),
  ]);
  // Renters only see Available listings, so homes they already rent are missing from
  // /properties. Load those separately so their home, units and issue form work.
  const listedIds = new Set(propertiesData.properties.map((row) => row.id));
  const rentedIds = [...new Set(applicationsData.applications
    .filter((row) => row.status === 'Accepted' && !listedIds.has(row.property_id)).map((row) => row.property_id))];
  const rentedHomes = await Promise.all(rentedIds.map((id) =>
    safe(request(`/properties/${id}`).then((data) => ({ ...data.property, myRental: true })), null)));
  propertiesData.properties.push(...rentedHomes.filter(Boolean));

  const orgs = orgsData.organizations || [];
  if (activeOrgId && !orgs.some((org) => String(org.id) === activeOrgId)) activeOrgId = '';
  const activeOrg = orgs.find((org) => String(org.id) === activeOrgId) || orgs[0] || null;
  const orgId = activeOrg?.id || null;

  const unitsRaw = await Promise.all(propertiesData.properties.map((property) =>
    safe(request(`/properties/${property.id}/units`).then((data) => (data.units || []).map((unit) => ({ ...unit, property_id: property.id }))), [])
  ));
  const units = unitsRaw.flat();

  const orgReads = orgId ? {
    audit: request(`/orgs/${orgId}/audit?limit=100`),
    leads: request(`/orgs/${orgId}/leads`),
    vendors: request(`/orgs/${orgId}/vendors`),
    assignees: request(`/orgs/${orgId}/assignees`),
    docs: request(`/orgs/${orgId}/documents`),
    preventive: request(`/orgs/${orgId}/preventive`),
    terms: request(`/orgs/${orgId}/commission-terms`),
    settings: request(`/orgs/${orgId}/settings`),
    orgDashboard: request(`/orgs/${orgId}/dashboard`),
  } : {};
  const orgKeys = Object.keys(orgReads);
  const orgValues = await Promise.all(orgKeys.map((key) => safe(orgReads[key], {})));
  const orgData = Object.fromEntries(orgKeys.map((key, index) => [key, orgValues[index]]));

  const audit = orgData.audit || { events: [] };
  const leads = orgData.leads || { leads: [] };
  const vendors = orgData.vendors || { vendors: [] };
  const assignees = orgData.assignees || { assignees: [] };
  const docsData = orgData.docs || { documents: [] };
  const preventiveData = orgData.preventive || { preventive: [] };
  const terms = orgData.terms || { terms: [] };
  const settings = orgData.settings || { settings: {} };
  const orgDashboard = orgData.orgDashboard || { summary: {} };

  const accepted = applicationsData.applications.filter((row) => row.status === 'Accepted');
  const tenantIdFor = (propertyId, renterId) => accepted.find((row) => row.property_id === propertyId && row.renter_id === renterId)?.unit_id || '';

  const properties = propertiesData.properties.map((row) => {
    const open = ticketsData.tickets.filter((ticket) => ticket.property_id === row.id && !['Resolved', 'Skipped'].includes(ticket.status));
    const urgent = open.filter((ticket) => ticket.priority === 'Urgent').length;
    return {
      id: row.id, name: row.title, address: row.address, city: cityOf(row.address), state: '',
      units: row.unit_count, health: Math.max(40, 100 - open.length * 4 - urgent * 8),
      type: row.property_type === 'Office/Commercial' ? 'Commercial' : 'Residential',
      propertyType: row.property_type, rent: row.monthly_rent, bedrooms: row.bedrooms,
      furnishing: row.furnished || 'Unfurnished', amenities: String(row.amenities || '').split(',').map((item) => item.trim()).filter(Boolean),
      availability: row.status === 'Available' ? 'Available' : 'Occupied', image: row.image_url,
      verification_status: row.verification_status, org_id: row.org_id, lat: row.latitude, lng: row.longitude,
      myRental: Boolean(row.myRental),
    };
  });

  const unitsView = units.map((row) => {
    const application = accepted.find((item) => item.unit_id === row.id);
    return {
      id: row.id, number: row.unit_label, propertyId: row.property_id,
      tenantId: application?.renter_id || '', bedrooms: application?.property_type === 'Apartment' ? 2 : 1,
      occupancy: row.status === 'Rented' ? 'Occupied' : 'Vacant',
    };
  });

  const tenants = accepted.map((row) => ({
    id: row.renter_id, name: row.renter_name, email: row.renter_email, phone: '',
    unitId: row.unit_id || '', since: ts(row.accepted_at)?.slice(0, 10) || '',
  }));

  const technicians = [
    ...assignees.assignees.map((row) => ({ id: row.id, name: row.name, trade: row.role === 'technician' ? 'General repairs' : 'Coordination', rating: '—', jobs: 0, status: 'Available', initials: row.name.slice(0, 2).toUpperCase() })),
    ...vendors.vendors.map((row) => ({ id: `v-${row.id}`, name: row.name, trade: row.service_type, rating: '—', jobs: 0, status: 'Available', initials: row.name.slice(0, 2).toUpperCase() })),
  ];

  const requests = ticketsData.tickets.map((row) => ({
    id: row.id, title: row.title, description: row.description, category: row.category,
    priority: row.priority, status: row.status === 'Skipped' ? 'Resolved' : row.status, rawStatus: row.status,
    tenantId: row.renter_id, propertyId: row.property_id, unitId: tenantIdFor(row.property_id, row.renter_id),
    // Vendors share the technician picker with org members, prefixed "v-" to keep the ids distinct.
    technicianId: row.assignee_id || (row.vendor_id ? `v-${row.vendor_id}` : ''), vendorId: row.vendor_id || '',
    managerNote: row.manager_note || '',
    createdAt: ts(row.created_at), updatedAt: ts(row.updated_at), scheduledAt: ts(row.scheduled_at),
    estimatedCost: rupees(row.repair_cost_paise), emergency: Boolean(row.emergency),
    isOverdue: Boolean(row.is_overdue), similarCount: row.similar_issue_count, residentCount: row.similar_resident_count,
    attachments: (row.photos || []).map((photo) => ({ name: photo.caption || 'Photo', type: 'image/*', data: photo.url })),
    timeline: (row.history || []).map((event) => ({ label: event.new_status ? `Status: ${event.new_status}` : event.event_type, at: ts(event.created_at), actor: event.actor_name || 'PropManager' })),
    comments: row.manager_note ? [{ author: 'Broker', text: row.manager_note, at: ts(row.updated_at), visibility: 'Internal' }] : [],
    feedback: null,
  }));

  const visits = requests.filter((row) => row.scheduledAt).map((row) => ({
    id: `s-${row.id}`, requestId: row.id, technicianId: row.technicianId, startsAt: row.scheduledAt,
    duration: '1 hr', status: 'Confirmed',
  }));

  const preventive = (preventiveData.preventive || []).map((row) => ({
    id: row.id, title: row.title, propertyId: row.property_id, frequency: row.frequency,
    nextDate: ts(row.next_date), vendorId: row.vendor_id ? `v-${row.vendor_id}` : '', status: row.status,
  }));

  const notifications = notificationsData.notifications.map((row) => ({
    id: row.id, title: row.title, detail: row.body, time: ts(row.created_at),
    unread: !row.is_read, icon: row.type === 'ticket' ? 'wrench' : row.type === 'application' ? 'people' : 'bell',
  }));

  const activity = audit.events.map((row) => ({
    id: row.id, actor: row.actor_name || 'PropManager', action: row.action, detail: row.details,
    time: ts(row.created_at), type: row.entity_type,
  }));

  const documents = [
    ...(docsData.documents || []).map((row) => ({ id: row.id, name: row.name, type: row.type, propertyId: row.property_id, size: row.size_label, updatedAt: ts(row.created_at), url: row.url })),
    ...requests.flatMap((row) => row.attachments.map((file, index) => ({
      id: `${row.id}-${index}`, name: file.name, type: 'JPG', propertyId: row.propertyId,
      size: '—', updatedAt: row.updatedAt, url: file.data,
    }))),
  ];

  const payments = commissionsData.commissions.map((row) => ({
    id: row.id, tenantId: row.renter_id, propertyId: row.property_id,
    amount: rupees(row.amount_paise), dueDate: `${row.billing_period}-01`, status: row.status === 'Waived' ? 'Paid' : row.status === 'Paid' ? 'Paid' : 'Due',
    method: `${(row.rate_basis_points / 100).toFixed(0)}% ledger`,
  }));

  const meetings = enquiries.enquiries.map((row) => ({
    id: row.id, propertyId: row.property_id, tenantId: row.renter_id, requester: row.renter_name || 'Renter',
    type: 'Viewing request', startsAt: row.visit_date || '', notes: row.message, status: row.status, createdAt: ts(row.created_at),
  }));

  snapshot = { user, orgId, orgs };
  const result = {
    properties, units: unitsView, tenants, technicians, requests, visits,
    preventive, notifications, activity, documents, payments, meetings,
    leads: leads.leads, vendors: vendors.vendors, orgs,
    shortlists: shortlists.properties.map((row) => row.id), savedSearches: savedSearches.searches,
    applications: applicationsData.applications,
    orgDetail: orgId ? {
      id: orgId, name: activeOrg?.name || '', role: activeOrg?.member_role || (user.role === 'broker' ? 'broker' : 'member'),
      members: assignees.assignees, invitations: [], terms: terms.terms,
      settings: settings.settings, leads: leads.leads, audit: audit.events,
      vendors: vendors.vendors,
    } : null,
    analytics: analyticsData || {}, orgAnalytics: orgDashboard.summary || {}, commissions: commissionsData.commissions || [],
  };
  writeCachedSnapshot(activeCacheKey, result);
  return result;
}


export async function loadCollection(collection) {
  // If cachePromise was set to null by invalidate(), loadAll() must be called.
  if (!cachePromise) cachePromise = loadAll().catch((err) => { cachePromise = null; throw err; });
  const data = await cachePromise;
  return data[collection] || [];
}


export async function createRecord(collection, payload) {
  let operation;
  if (collection === 'requests') {
    const categoryMap = { HVAC: 'Maintenance', Cleaning: 'Cleanliness/facilities', 'Pest control': 'Other', Safety: 'Personal safety' };
    operation = request('/tickets', { method: 'POST', body: JSON.stringify({ property_id: payload.propertyId, renter_id: payload.renterId || null, title: payload.title, description: payload.description, category: categoryMap[payload.category] || payload.category, priority: payload.priority }) });
  } else if (collection === 'properties') {
    operation = request('/properties', { method: 'POST', body: JSON.stringify({ title: payload.name, address: payload.address, monthly_rent: payload.rent || 25000, unit_count: payload.units || 1, image_url: payload.image || '', property_type: payload.propertyType || 'Apartment', org_id: snapshot.orgId || activeOrgId || null }) });
  } else if (collection === 'units') {
    operation = request(`/properties/${payload.propertyId}/units`, { method: 'POST', body: JSON.stringify({ unit_label: payload.number, monthly_rent: payload.rent || 25000 }) });
  } else if (['tenants', 'technicians', 'documents', 'preventive'].includes(collection)) {
    const orgId = await organizationIdForWrite();
    if (collection === 'tenants') operation = request(`/orgs/${orgId}/leads`, { method: 'POST', body: JSON.stringify({ name: payload.name, email: payload.email, phone: payload.phone || '', source: 'Manual' }) });
    if (collection === 'technicians') operation = request(`/orgs/${orgId}/vendors`, { method: 'POST', body: JSON.stringify({ name: payload.name, service_type: payload.trade }) });
    if (collection === 'documents') operation = request(`/orgs/${orgId}/documents`, { method: 'POST', body: JSON.stringify({ name: payload.name, url: payload.url, property_id: payload.propertyId || 0, type: payload.type || 'PDF', size_label: payload.size || '—' }) });
    if (collection === 'preventive') operation = request(`/orgs/${orgId}/preventive`, { method: 'POST', body: JSON.stringify({ title: payload.title || payload.name, property_id: payload.propertyId || 0, frequency: payload.frequency || 'Monthly', next_date: Math.floor(new Date(payload.nextDate).getTime() / 1000) }) });
  } else if (collection === 'feedback') operation = request(`/tickets/${payload.ticketId}/feedback`, { method: 'POST', body: JSON.stringify({ rating: payload.rating, comment: payload.comment || '' }) });
  else if (collection === 'meetings') operation = request(`/properties/${payload.propertyId}/enquiries`, { method: 'POST', body: JSON.stringify({ message: payload.notes || '', visit_date: payload.startsAt || '' }) });
  else return payload;

  const result = await operation;
  invalidate();
  return result;
}

export async function updateRecord(collection, id, patch) {
  if (collection === 'requests') {
    // The status endpoint replaces manager_note, so always send the current note:
    // the newest internal comment (where a new note is added), else the stored one.
    const latestInternal = (patch.comments || []).filter((c) => c.visibility === 'Internal').at(-1)?.text;
    const managerNote = patch.manager_note ?? latestInternal ?? patch.managerNote ?? '';
    // Skipped issues display as Resolved; don't silently turn them into Resolved on unrelated edits.
    const status = patch.status === 'Resolved' && patch.rawStatus === 'Skipped' ? 'Skipped' : patch.status;
    const statusPatch = status ? request(`/tickets/${id}`, { method: 'PATCH', body: JSON.stringify({ status, manager_note: managerNote }) }) : null;
    const ops = {};
    if ('technicianId' in patch) {
      const assigned = String(patch.technicianId || '');
      if (assigned.startsWith('v-')) { ops.vendor_id = Number(assigned.slice(2)); ops.assignee_id = null; }
      else { ops.assignee_id = assigned ? Number(assigned) : null; ops.vendor_id = null; }
    }
    if ('estimatedCost' in patch) ops.repair_cost_paise = Math.round(Number(patch.estimatedCost || 0) * 100);
    if ('scheduledAt' in patch) ops.scheduled_at = patch.scheduledAt ? Math.floor(new Date(patch.scheduledAt).getTime() / 1000) : null;
    if ('emergency' in patch) ops.emergency = Boolean(patch.emergency);
    const opsPatch = Object.keys(ops).length ? request(`/tickets/${id}/operations`, { method: 'PATCH', body: JSON.stringify(ops) }) : null;
    await Promise.all([statusPatch, opsPatch].filter(Boolean));
    invalidate();
    return patch;
  }
  if (collection === 'notifications') {
    const result = await request(`/notifications/${id}/read`, { method: 'PATCH', body: '{}' });
    invalidate();
    return result;
  }
  return patch;
}

export async function deleteRecord(collection, id) {
  if (collection === 'notifications') {
    const result = await request('/notifications/read-all', { method: 'POST', body: '{}' });
    invalidate();
    return result;
  }
  return true;
}

import { loadCollection, createRecord, updateRecord, deleteRecord, invalidate, auth } from './backendAdapter.js';

// The public site always uses the live API. There is no browser-local demo
// dataset and no client-side role switching.
export const provider = {
  mode: 'api',
  auth,
  invalidate,
  list: (collection) => loadCollection(collection),
  async get(collection, id) {
    const rows = await loadCollection(collection);
    const record = rows.find((item) => String(item.id) === String(id));
    if (!record) throw new Error('This record could not be found.');
    return record;
  },
  create: (collection, payload) => createRecord(collection, payload),
  update: (collection, id, patch) => updateRecord(collection, id, patch),
  remove: (collection, id) => deleteRecord(collection, id),
};

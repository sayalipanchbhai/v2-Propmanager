import { demoData } from '../data/demoData.js';
import { apiConfig } from './apiClient.js';
import { loadCollection, createRecord, updateRecord, deleteRecord, invalidate, auth } from './backendAdapter.js';

const STORAGE_KEY = 'propmanager.demo.v1';
const copy = (value) => structuredClone(value);
const initial = () => copy(demoData);
let cache;
const read = () => {
  if (cache) return cache;
  try { cache = JSON.parse(localStorage.getItem(STORAGE_KEY)) || initial(); }
  catch { cache = initial(); }
  const sample = initial();
  cache.meetings ||= [];
  cache.payments ||= sample.payments || [];
  return cache;
};
const persist = () => localStorage.setItem(STORAGE_KEY, JSON.stringify(read()));
const wait = (ms = 120) => new Promise((resolve) => setTimeout(resolve, ms));
const demo = async (collection) => { await wait(); return copy(read()[collection] || []); };
const isApi = () => apiConfig.mode !== 'demo';

export const provider = {
  mode: apiConfig.mode,
  auth,
  invalidate,
  async list(collection) {
    if (isApi()) return loadCollection(collection);
    return demo(collection);
  },
  async get(collection, id) {
    if (isApi()) {
      const rows = await loadCollection(collection);
      const record = rows.find((item) => String(item.id) === String(id));
      if (!record) throw new Error('This record could not be found.');
      return record;
    }
    const record = read()[collection]?.find((item) => item.id === id);
    if (!record) throw new Error('This record could not be found.');
    await wait(); return copy(record);
  },
  async create(collection, payload) {
    if (isApi()) return createRecord(collection, payload);
    const data = read(); const record = { ...payload, id: payload.id || `${collection.slice(0, 2)}-${Date.now()}` };
    data[collection] ||= []; data[collection].unshift(record); persist(); return copy(record);
  },
  async update(collection, id, patch) {
    if (isApi()) return updateRecord(collection, id, patch);
    const data = read(); const index = data[collection]?.findIndex((item) => item.id === id);
    if (index < 0) throw new Error('This record could not be found.');
    data[collection][index] = { ...data[collection][index], ...patch }; persist(); return copy(data[collection][index]);
  },
  async remove(collection, id) {
    if (isApi()) return deleteRecord(collection, id);
    const data = read(); data[collection] = (data[collection] || []).filter((item) => item.id !== id); persist(); return true;
  },
  async resetDemo() { cache = initial(); persist(); invalidate(); return copy(cache); },
};

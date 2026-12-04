/* Dopamine studio: the same rules as bot/dopamine_bot/engine.py (question -> answer parts, procedure picker,
   YClients link). Used by the bot and Direct emulators; bot/tests/test_js_engine.py checks both give equal results.
   Works in the browser (window.DopaEngine) and in node (module.exports). Data: {config, faq} from data/data.js. */
(function (root) {
  'use strict';
  const MAX_SERVICES = 3, MAX_FAQ = 2;

  function norm(text) {
    let t = String(text || '').toLowerCase().replace(/ё/g, 'е');
    t = t.replace(/[^\p{L}\p{N}_\s]/gu, ' ');
    return ' ' + t.replace(/\s+/g, ' ').trim() + ' ';
  }
  const has = (t, keys) => keys.some(k => t.includes(k));

  function matchServices(cfg, t) {
    const owners = {};
    cfg.services.forEach(s => s.keys.forEach(k => { owners[k] = (owners[k] || 0) + 1; }));
    let hits = [];
    cfg.services.forEach(s => { const ks = s.keys.filter(k => t.includes(k)); if (ks.length) hits.push([s.id, ks]); });
    if (!hits.length) return [];
    const unique = hits.filter(([, ks]) => ks.some(k => owners[k] === 1));
    if (unique.length) hits = unique;
    const all = hits.flatMap(([, ks]) => ks);
    return hits.filter(([, ks]) => !ks.every(k => all.some(o => k !== o && o.includes(k)))).map(([id]) => id).slice(0, MAX_SERVICES);
  }

  function result(kind, o) {
    return Object.assign({kind, services: [], faq: [], price_list: false, reason: ''}, o || {});
  }

  function analyze(data, text) {
    const cfg = data.config, f = data.faq, h = cfg.handoff, t = norm(text);
    if (has(t, h.risky_keys)) return result('handoff', {reason: 'risky'});
    if (has(t, h.human_keys)) return result('handoff', {reason: 'human'});
    const services = matchServices(cfg, t);
    const faq = f.items.filter(it => has(t, it.keys)).map(it => it.id).slice(0, MAX_FAQ);
    const price = has(t, f.price_keys), duration = has(t, f.duration_keys);
    if (has(t, f.picker_keys) && !services.length) return result('picker', {faq});
    if (services.length || faq.length) return result('answer', {services, faq});
    if (price || duration) return result('answer', {price_list: true});
    if (has(t, f.greeting_keys)) return result('greeting');
    return result('unknown');
  }

  function pick(data, zone, goal, budget) {
    const cfg = data.config, b = cfg.picker.budgets.find(x => x.id === budget);
    const pool = cfg.services.filter(s => s.zone === zone && s.goal === goal)
      .sort((a, c) => a.price_from - c.price_from || (a.id < c.id ? -1 : a.id > c.id ? 1 : 0));
    const fit = pool.filter(s => b.min <= s.price_from && s.price_from <= b.max);
    if (fit.length) return {ids: fit.slice(0, 2).map(s => s.id), inBudget: true};
    const dist = s => Math.min(Math.abs(s.price_from - b.min), Math.abs(s.price_from - b.max));
    const near = pool.slice().sort((a, c) => dist(a) - dist(c) || a.price_from - c.price_from);
    return {ids: near.slice(0, 1).map(s => s.id), inBudget: false};
  }

  function bookingUrl(data, serviceId) {
    const cfg = data.config, s = serviceId ? cfg.services.find(x => x.id === serviceId) : null;
    const tpl = cfg.booking.service_url_template || '';
    if (s && s.yclients_id && tpl.includes('{id}')) return tpl.split('{id}').join(String(s.yclients_id));
    return cfg.booking.url;
  }
  const resultBookingUrl = (data, r) => bookingUrl(data, r.services.length === 1 ? r.services[0] : null);

  const api = {norm, matchServices, analyze, pick, bookingUrl, resultBookingUrl};
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.DopaEngine = api;
})(typeof window !== 'undefined' ? window : globalThis);

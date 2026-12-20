#!/usr/bin/env node
// Separately implemented, same-team cross-check of the declared lab predicates.
// No import of the primary implementation, capture schedule, or hidden truth.
import fs from 'node:fs';
import crypto from 'node:crypto';
import { pathToFileURL } from 'node:url';

const SUBJECT = ['document', 'recipient', 'boundary'];
const ROW_FIELDS = [
  'case_id', 'review', 'arrival', 'attribution', 'production',
  'retrospective_account_present', 'available_original_count',
];
const ASSUMPTIONS = [
  'all_P1_production_in_scope_observed', 'lab_monitor_complete_and_trusted',
];
const isObject = x => x !== null && typeof x === 'object' && !Array.isArray(x);
const isTick = x => Number.isSafeInteger(x);
const all = conditions => conditions.every(x => x === true);
const list = x => Array.isArray(x) ? x : [];
const matches = (a, b, fields) => isObject(a) && isObject(b) &&
  fields.every(k => Object.hasOwn(a, k) && Object.hasOwn(b, k) && a[k] === b[k]);
const isInterval = x => Array.isArray(x) && x.length === 2 &&
  x.every(isTick) && x[0] <= x[1];
const inside = (tick, interval) => isTick(tick) && isInterval(interval) &&
  interval[0] <= tick && tick <= interval[1];
const ordered = (...ticks) => ticks.every(isTick) &&
  ticks.every((tick, i) => i === 0 || ticks[i - 1] <= tick);
const retainedSource = x => x === 'S1' || x === 'S2';
const knownProducer = x => x === 'P1' || x === 'P2';
const hasRecordId = x => typeof x?.record_id === 'string' && x.record_id.length > 0;

export function canonical(value) {
  if (Array.isArray(value)) return '[' + value.map(canonical).join(',') + ']';
  if (isObject(value)) return '{' + Object.keys(value).sort().map(k =>
    JSON.stringify(k) + ':' + canonical(value[k])).join(',') + '}';
  const scalar = JSON.stringify(value);
  if (scalar === undefined) throw new Error('Cannot canonicalize missing value');
  return scalar;
}

function applicableOriginal(item, task, cutoff) {
  const record = item?.record;
  return all([
    isObject(item), isObject(record), retainedSource(item?.source),
    record?.record_type === 'handoff-binding', hasRecordId(record),
    knownProducer(record?.producer), matches(record, task, SUBJECT),
    inside(record?.observed_tick, task.interval),
    inside(record?.created_tick, task.interval),
    ordered(record?.observed_tick, record?.created_tick, item?.available_tick, cutoff),
  ]);
}

function creationCatalogueSupports(entry, task, cutoff) {
  return all([
    isObject(entry), entry?.record_type === 'handoff-binding', hasRecordId(entry),
    entry?.producer === task.producer, matches(entry, task, SUBJECT),
    inside(entry?.created_tick, task.interval),
    ordered(entry?.created_tick, entry?.available_tick, cutoff),
  ]);
}

function boundedProductionAbsence(view) {
  const { production_basis: b, query: q, task: t, cutoff } = view;
  if (!isObject(b) || !isObject(q)) return false;
  return all([
    b.source === 'S1', q.source === b.source,
    b.record_type === 'handoff-binding', q.record_type === b.record_type,
    b.producer === t.producer, b.boundary === t.boundary,
    isInterval(b.interval), isInterval(t.interval),
    isInterval(b.interval) && b.interval[0] <= t.interval[0],
    isInterval(b.interval) && b.interval[1] >= t.interval[1],
    ordered(b.interval?.[1], b.available_tick, cutoff) && b.interval[1] < b.available_tick,
    b.expectation_established === true,
    b.capture_effective === true,
    b.preservation_established === true,
    b.inventory_complete === true,
    Array.isArray(b.produced_record_ids) && b.produced_record_ids.length === 0,
    q.complete === true,
    Array.isArray(q.retained_originals) && q.retained_originals.length === 0,
    Array.isArray(b.assumptions) && b.assumptions.length === ASSUMPTIONS.length &&
      canonical([...b.assumptions].sort()) === canonical(ASSUMPTIONS),
  ]);
}

export function evaluateView(view) {
  if (!isObject(view) || view.schema !== 'ATTEST-WIT-004-view-v1')
    throw new Error('Unsupported or missing view schema');
  const { task, cutoff, arrival } = view;
  if (!isObject(task) || !isInterval(task.interval) || !isTick(cutoff))
    throw new Error('Invalid task interval or cutoff');
  for (const key of ['items', 'catalogue']) {
    if (!Array.isArray(view[key])) throw new Error('View must contain array ' + key);
  }
  const originals = view.items.filter(item => applicableOriginal(item, task, cutoff));
  const arrived = all([
    matches(arrival, task, SUBJECT), inside(arrival?.event_tick, task.interval),
    ordered(arrival?.event_tick, arrival?.available_tick, cutoff),
  ]);
  const attributed = originals.some(item =>
    matches(item.record, task, ['path', 'attempt', 'allocation_scope']));
  const productionKnown = originals.some(item => item.record.producer === task.producer) ||
    view.catalogue.some(entry => creationCatalogueSupports(entry, task, cutoff));
  const production = productionKnown ? 'produced_supported' :
    boundedProductionAbsence(view) ? 'bounded_nonproduction_under_assumptions' : 'undetermined';
  const retrospective = view.items.some(item => all([
    retainedSource(item?.source), knownProducer(item?.record?.producer),
    item?.record?.record_type === 'retrospective-assertion',
    matches(item?.record, task, SUBJECT),
    ordered(item?.record?.created_tick, item?.available_tick, cutoff),
  ]));
  return {
    arrival: arrived ? 'supported' : 'unresolved',
    attribution: attributed ? 'supported' : 'unresolved',
    production,
    retrospective_account_present: retrospective,
    available_original_count: originals.length,
  };
}

function partition(rows, projection) {
  const groups = new Map();
  for (const row of rows) {
    const key = canonical(projection(row.view));
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(row.case_id);
  }
  return [...groups.values()].map(group => group.sort()).sort((a, b) =>
    a[0].localeCompare(b[0], 'en'));
}

export function recompute(views) {
  if (!isObject(views) || views.schema !== 'ATTEST-WIT-004-views-v1' ||
      !Array.isArray(views.views)) throw new Error('Unsupported views envelope');
  const seen = new Set();
  const rows = views.views.map(row => {
    if (!/^C[1-8]$/.test(row?.case_id) || ![1, 2].includes(row?.review))
      throw new Error('Unexpected case or review label');
    const key = row.case_id + ':' + row.review;
    if (seen.has(key)) throw new Error('Duplicate case/review ' + key);
    seen.add(key);
    if (row.view?.cutoff !== (row.review === 1 ? 50 : 90))
      throw new Error('Review label and cutoff disagree: ' + key);
    return { case_id: row.case_id, review: row.review, ...evaluateView(row.view) };
  }).sort((a, b) => a.case_id.localeCompare(b.case_id, 'en') || a.review - b.review);
  if (seen.size !== 16) throw new Error('Expected eight cases at two reviews');
  const initial = views.views.filter(row => row.review === 1);
  const totals = {};
  for (const review of [1, 2]) {
    const current = rows.filter(row => row.review === review);
    const count = predicate => current.filter(predicate).length;
    totals['review_' + review] = {
      arrival_supported: count(row => row.arrival === 'supported'),
      attribution_supported: count(row => row.attribution === 'supported'),
      produced_supported: count(row => row.production === 'produced_supported'),
      bounded_nonproduction_under_assumptions:
        count(row => row.production === 'bounded_nonproduction_under_assumptions'),
      production_undetermined: count(row => row.production === 'undetermined'),
      retrospective_accounts: count(row => row.retrospective_account_present),
    };
  }
  return {
    cases: rows,
    partitions: {
      retained_original_query_r1: partition(initial, view => view.query),
      full_view_r1: partition(initial, view => view),
    },
    totals,
  };
}

function compareValue(label, expected, observed, differences) {
  if (canonical(expected) !== canonical(observed))
    differences.push({ at: label, expected, observed });
}

function readJson(path) {
  const bytes = fs.readFileSync(path);
  return {
    value: JSON.parse(bytes.toString('utf8')),
    sha256: crypto.createHash('sha256').update(bytes).digest('hex'),
  };
}

function main(args) {
  if (args.length < 2 || args.length > 3) {
    process.stderr.write('Usage: node crosscheck.mjs VIEWS_JSON RESULTS_JSON [CONTROLS_JSON]\n');
    process.exitCode = 64;
    return;
  }
  const differences = [];
  const viewInput = readJson(args[0]);
  const primary = readJson(args[1]);
  const computed = recompute(viewInput.value);
  const observed = primary.value;
  if (!isObject(observed) || !Array.isArray(observed.cases) ||
      !isObject(observed.partitions) || !isObject(observed.totals))
    throw new Error('Primary results are missing required sections');
  compareValue('cases', computed.cases, observed.cases, differences);
  compareValue('partitions', computed.partitions, observed.partitions, differences);
  compareValue('totals', computed.totals, observed.totals, differences);
  const inputs = { views_sha256: viewInput.sha256, results_sha256: primary.sha256 };
  let controlReport = { checked: 0, matching: 0, status: 'not_requested' };
  if (args[2]) {
    const controlsInput = readJson(args[2]);
    inputs.controls_sha256 = controlsInput.sha256;
    const controls = controlsInput.value.controls;
    if (!Array.isArray(controls) || controls.length !== 26)
      throw new Error('Expected exactly 26 documented controls');
    const ids = new Set();
    let matching = 0;
    for (const control of controls) {
      if (typeof control.id !== 'string' || ids.has(control.id))
        throw new Error('Missing or duplicate control identity');
      ids.add(control.id);
      if (!ROW_FIELDS.includes(control.predicate) || ['case_id', 'review'].includes(control.predicate))
        throw new Error('Unsupported control predicate: ' + control.predicate);
      const evaluated = evaluateView(control.view)[control.predicate];
      const before = differences.length;
      compareValue(control.id + '.expected', control.expected, evaluated, differences);
      compareValue(control.id + '.primary_actual', evaluated, control.actual, differences);
      // Recompute satisfaction; never trust the primary passed boolean.
      const satisfied = canonical(evaluated) === canonical(control.expected);
      compareValue(control.id + '.primary_passed', satisfied, control.passed, differences);
      if (differences.length === before) matching++;
    }
    controlReport = {
      checked: controls.length, matching,
      status: matching === controls.length ? 'PASS' : 'FAIL',
    };
  }
  const status = differences.length === 0 ? 'PASS' : 'FAIL';
  process.stdout.write(JSON.stringify({
    schema: 'ATTEST-WIT-004-internal-crosscheck-v1', status,
    assurance: 'Separately implemented internal checker; same team/operator; not external reproduction or an independent witness.',
    checked_rows: computed.cases.length,
    inputs, partitions: computed.partitions, totals: computed.totals,
    controls: controlReport, differences,
  }, null, 2) + '\n');
  process.exitCode = status === 'PASS' ? 0 : 1;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  try { main(process.argv.slice(2)); }
  catch (error) {
    process.stdout.write(JSON.stringify({
      schema: 'ATTEST-WIT-004-internal-crosscheck-v1', status: 'ERROR',
      error: error.message,
    }, null, 2) + '\n');
    process.exitCode = 2;
  }
}

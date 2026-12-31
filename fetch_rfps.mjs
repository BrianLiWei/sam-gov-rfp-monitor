#!/usr/bin/env node
/**
 * Fetch active SAM.gov RFPs & Contracting Officer contacts via Apify (zero dependencies).
 * Requires APIFY_TOKEN in the environment. Never prints or logs the token.
 */
import { writeFileSync } from 'node:fs';

const ENDPOINT =
  'https://api.apify.com/v2/acts/open-registry-labs~us-sam-gov-contracts/run-sync-get-dataset-items';

const CSV_FIELDS = [
  'solicitationNumber',
  'title',
  'noticeType',
  'department',
  'agency',
  'primaryNaics',
  'pscCode',
  'setAside',
  'responseDeadline',
  'placeOfPerformanceCity',
  'placeOfPerformanceState',
  'primaryContactName',
  'primaryContactEmail',
  'primaryContactPhone',
  'leadScore',
  'samUrl',
];

function parseArgs(argv) {
  const opts = {
    maxResults: 25,
    csv: 'sam_rfps.csv',
    md: 'sam_rfps_digest.md',
    activeOnly: true,
  };
  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    const next = () => argv[++i];
    if (arg === '--query') opts.query = next();
    else if (arg === '--naics') opts.naicsCodes = next().split(',').map((s) => s.trim()).filter(Boolean);
    else if (arg === '--set-aside') opts.setAsides = next().split(',').map((s) => s.trim()).filter(Boolean);
    else if (arg === '--states') opts.states = next().split(',').map((s) => s.trim()).filter(Boolean);
    else if (arg === '--posted-after') opts.postedAfter = next();
    else if (arg === '--max-results') opts.maxResults = Number(next());
    else if (arg === '--include-inactive') opts.activeOnly = false;
    else if (arg === '--csv') opts.csv = next();
    else if (arg === '--md') opts.md = next();
    else if (arg === '--help' || arg === '-h') {
      console.log(
        'Usage: node fetch_rfps.mjs [--query TEXT] [--naics 541511,541512] [--set-aside SBA,8A] [--states VA,TX] [--posted-after YYYY-MM-DD] [--max-results 25]',
      );
      process.exit(0);
    }
  }
  return opts;
}

function csvEscape(value) {
  const str = value == null ? '' : String(value);
  return /[",\n\r]/.test(str) ? `"${str.replace(/"/g, '""')}"` : str;
}

async function main() {
  const opts = parseArgs(process.argv.slice(2));
  const token = process.env.APIFY_TOKEN?.trim();
  if (!token) {
    console.error('Error: set APIFY_TOKEN in your environment.');
    process.exit(1);
  }

  const payload = {
    activeOnly: opts.activeOnly,
    includeFullDetails: true,
    maxResults: opts.maxResults,
  };
  if (opts.query) payload.query = opts.query;
  if (opts.naicsCodes?.length) payload.naicsCodes = opts.naicsCodes;
  if (opts.setAsides?.length) payload.setAsides = opts.setAsides;
  if (opts.states?.length) payload.states = opts.states;
  if (opts.postedAfter) payload.postedAfter = opts.postedAfter;

  const res = await fetch(ENDPOINT, {
    method: 'POST',
    headers: {
      Authorization: `Bearer ${token}`,
      'Content-Type': 'application/json',
      Accept: 'application/json',
    },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const body = (await res.text()).slice(0, 300);
    throw new Error(`Apify API HTTP ${res.status}: ${body}`);
  }
  const items = await res.json();
  if (!Array.isArray(items)) throw new Error('Unexpected API response shape.');

  const csvLines = [CSV_FIELDS.join(',')];
  for (const item of items) {
    csvLines.push(CSV_FIELDS.map((k) => csvEscape(item[k])).join(','));
  }
  writeFileSync(opts.csv, `${csvLines.join('\n')}\n`, 'utf8');

  const now = new Date().toISOString().replace('T', ' ').slice(0, 16) + ' UTC';
  const sorted = [...items].sort((a, b) => (b.leadScore ?? 0) - (a.leadScore ?? 0));
  const mdLines = [
    `# SAM.gov RFP Digest (${now})`,
    '',
    ...(opts.query ? [`Filter query: \`${opts.query}\``] : []),
    `Total opportunities: **${items.length}**`,
    '',
    '| Score | Solicitation | Agency | NAICS | Set-Aside | Due | Contact |',
    '| ---: | --- | --- | --- | --- | --- | --- |',
  ];
  for (const item of sorted) {
    const sol = item.solicitationNumber || item.opportunityId || 'N/A';
    const title = String(item.title || '').replace(/\|/g, '\\|').slice(0, 60);
    const solCell = item.samUrl ? `[${sol}](${item.samUrl}) — ${title}` : `${sol} — ${title}`;
    const agency = String(item.agency || item.department || '').replace(/\|/g, '\\|');
    const due = String(item.responseDeadline || '').slice(0, 10);
    const contact = item.primaryContactEmail || item.primaryContactName || '';
    mdLines.push(
      `| ${item.leadScore ?? ''} | ${solCell} | ${agency} | ${item.primaryNaics ?? ''} | ${item.setAside ?? ''} | ${due} | ${contact} |`,
    );
  }
  writeFileSync(opts.md, `${mdLines.join('\n')}\n`, 'utf8');
  console.log(`Saved ${items.length} SAM.gov opportunities to ${opts.csv} and ${opts.md}`);
}

main().catch((err) => {
  console.error(err instanceof Error ? err.message : String(err));
  process.exit(1);
});

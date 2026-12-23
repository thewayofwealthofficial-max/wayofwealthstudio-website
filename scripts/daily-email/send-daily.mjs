#!/usr/bin/env node
// List emails, sent through Resend. From 2 Nov 2026 (Joel: 2 a week, value only, no ask);
// 5 Nov 2026: Tue and Thu ~8:00 UK (Joel), was Sun and Fri:
//   Thu  letter   (shape: Denise Duffield-Thomas's Tue/Sun emails)
//   Mon  news     (Money Mondays, 23 Dec 2026: the week's money news and what it means for you. See news.mjs)
//   The old story-led weekly note (type 'fridays') is off the timetable; it can still be run by hand.
// Monthly cycle (Denise): open the theme, teach, check in. The push in the last 9 days is off until the offer is set.
//
//   1. work out today's email type and month phase
//   2. shape: the latest matching competitor email from Gmail (structure only)
//   3. words: Joel's own passages from recent Fathom calls; facts only from voice.mjs + input
//   4. draft, then automatic checks and a separate fact check (up to 6 tries, problems fed back); skip the send if it still fails
//   5. send: review = to Joel only; live = to the list. Joel gets the full text on Telegram.
//
// PRIVACY: this repo and its logs are public. Never print Fathom passages or draft bodies to the log.
//
// MODES (DAILY_EMAIL_MODE): dry = draft + check, Telegram only · review = email Joel only · live = the list
//   approved = send one draft Joel has said yes to (DRAFT_ID), exactly as he read it, to the list
// MONEY MONDAYS NEEDS JOEL'S YES (23 Dec 2026: "nothing reaches your list without your yes"). Whatever mode is asked for,
// a newly written news email only ever goes to Joel. The one way to the list is mode 'approved'.
// EMAIL_TYPE (optional): news | letter | post | fridays, overrides the weekday.

import process from 'node:process';
import { readdir, readFile } from 'node:fs/promises';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { getAccessToken, listMessages, getMessageFull } from '../gmail-client.mjs';
import { systemPrompt, userPrompt, FROM_NAME, FROM_EMAIL, LINKS, THEMES, DEFAULT_THEME, JOEL_FACTS } from './voice.mjs';
import { draftEmail, factCheck } from './anthropic.mjs';
import { checkDraft, clean } from './safety.mjs';
import { recentJoelWords } from './fathom.mjs';
import { pickTalk } from '../voice/talk.mjs';
import { joelShare } from '../voice/own-words.mjs';
import { rs, findOrCreateAudience, addContact, listContacts, listBroadcasts, createBroadcast, sendBroadcast, setUnsubscribed } from './resend.mjs';
import { syncList } from './sync-list.mjs';
import { draftNews } from './news.mjs';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
let MODE = (process.env.DAILY_EMAIL_MODE || 'dry').toLowerCase().replace('test', 'review');
const MODEL = process.env.DAILY_EMAIL_MODEL || 'claude-sonnet-4-6';
const MAX_TRIES = 10; // 1 draft + 9 repairs (3 Nov 2026: 6 ran out on letters once the 35% floor came in)
const MIN_OWN = 0.35;
const DENISE = 'denisedt@c.kajabimail.net';
const MMB = 'lindsay@mindmoneybalance.com';

// Public testimonials: the only client names and words any email may use.
const TESTIMONIALS = [
  { who: 'Josh, yacht chef', quote: "You've taken money off the pedestal. Now it's just a tool. I'm in control of it, not it in control of me." },
  { who: 'Josh, yacht chef', quote: 'Book that first call with Joel. Just do it. One call is all it takes.' },
];

function need(name) {
  const v = process.env[name];
  if (!v) { console.error('FATAL: missing env var ' + name); process.exit(1); }
  return v;
}

async function telegram(text) {
  const token = process.env.TELEGRAM_BOT_TOKEN, chat = process.env.TELEGRAM_CHAT_ID;
  if (!token || !chat) return;
  try {
    await fetch(`https://api.telegram.org/bot${token}/sendMessage`, {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ chat_id: chat, text: text.slice(0, 3900), disable_web_page_preview: true }),
    });
  } catch (e) { console.error('Telegram notify failed:', e.message); }
}

function ukParts(d = new Date()) {
  const f = new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/London', weekday: 'short', year: 'numeric', month: '2-digit', day: '2-digit' });
  const p = Object.fromEntries(f.formatToParts(d).map((x) => [x.type, x.value]));
  return { weekday: p.weekday, year: +p.year, month: +p.month, day: +p.day, iso: `${p.year}-${p.month}-${p.day}` };
}

function pickType(weekday) {
  if (process.env.EMAIL_TYPE) return process.env.EMAIL_TYPE;
  return { Mon: 'news', Thu: 'letter' }[weekday] || null;
}

function pickPhase({ day }) {
  // 2 Nov 2026: no push phase (it sold the Cash Flow Session). The last days of the month are a check-in too.
  if (day >= 15) return 'checkin';
  if (day <= 4) return 'open';
  return 'teach';
}

// Latest competitor email for this slot, as a structure reference.
async function shapeReference(type) {
  if (!process.env.GMAIL_REFRESH_TOKEN) return null;
  const accessToken = await getAccessToken({ clientId: process.env.GMAIL_CLIENT_ID, clientSecret: process.env.GMAIL_CLIENT_SECRET, refreshToken: process.env.GMAIL_REFRESH_TOKEN });
  const from = type === 'fridays' ? MMB : DENISE;
  const refs = await listMessages({ accessToken, query: `from:${from} newer_than:35d`, maxResults: 25 });
  const msgs = [];
  for (const r of refs) msgs.push(await getMessageFull({ accessToken, id: r.id, maxChars: 6000 }));
  msgs.sort((a, b) => (Date.parse(b.date) || 0) - (Date.parse(a.date) || 0));
  const dow = (m) => new Date(m.date).toLocaleDateString('en-GB', { weekday: 'short', timeZone: 'Europe/London' });
  const isEpisode = (m) => /\bepisode\b/i.test(m.body);
  let pick;
  if (type === 'fridays') pick = msgs[0];
  else if (type === 'post') pick = msgs.find((m) => dow(m) === 'Thu' && isEpisode(m)) || msgs.find(isEpisode);
  else pick = msgs.find((m) => ['Tue', 'Sun'].includes(dow(m)) && !isEpisode(m)) || msgs.find((m) => !isEpisode(m));
  return pick ? { subject: pick.subject, body: pick.body, date: String(pick.date).slice(0, 16) } : null;
}

async function blogPosts() {
  const dir = join(ROOT, 'src', 'content', 'blog');
  const posts = [];
  for (const f of await readdir(dir)) {
    if (!/\.mdx?$/.test(f)) continue;
    const raw = await readFile(join(dir, f), 'utf8');
    const fm = raw.match(/^---\n([\s\S]*?)\n---/);
    if (!fm || /^draft:\s*true/m.test(fm[1])) continue;
    const title = (fm[1].match(/^title:\s*["']?(.+?)["']?\s*$/m) || [])[1];
    const date = (fm[1].match(/^pubDate:\s*["']?(.+?)["']?\s*$/m) || [])[1];
    if (!title || !date) continue;
    posts.push({ title, date: Date.parse(date) || 0, url: `${LINKS.blog}/${f.replace(/\.mdx?$/, '')}`, body: raw.slice(fm[0].length).trim() });
  }
  return posts.sort((a, b) => b.date - a.date);
}

// Joel's own domain takes over automatically once Resend has verified it.
async function senderEmail(key) {
  try {
    const res = await fetch('https://api.resend.com/domains', { headers: { Authorization: `Bearer ${key}` } });
    const j = await res.json();
    // Joel, 27 Sep: joel@wayofwealthcoaching.com once Resend has verified it; until then joelezekiel.com.
    const verified = new Set((j.data || []).filter((d) => d.status === 'verified').map((d) => d.name));
    const pick = ['wayofwealthcoaching.com', 'joelezekiel.com'].find((d) => verified.has(d));
    if (pick) return `joel@${pick}`;
  } catch { /* fall back */ }
  return FROM_EMAIL;
}

// Everyone on the list has already given their email, so the reset link tells the page
// to skip its email gate. Added here, not by the AI, so it is never forgotten.
const tagListLinks = (s) => s.replace(/https:\/\/wayofwealthcoaching\.com\/reset(?![\w/?#])/g, 'https://wayofwealthcoaching.com/reset?via=list');

const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

function toHtml(body, footerAddress) {
  const paras = body.split(/\n{2,}/).map((p) => {
    let h = esc(p).replace(/\n/g, '<br>');
    // Money Mondays: bold story headings and labels, small source lines.
    h = h.replace(/^## (.+)$/, '<strong>$1</strong>').replace(/^- /, '&bull; ').replace(/^(\d\. .+)$/, '<strong>$1</strong>').replace(/^(What it means for you:|What you can do:)/, '<strong>$1</strong>');
    if (/^(Source: .+|General information, not personal financial advice\.)$/.test(h)) h = `<span style="font-size:13px;color:#777;">${h}</span>`;
    h = h.replace(/(https?:\/\/[^\s<]+)/g, '<a href="$1" style="color:#1C2A3A;font-weight:bold;">$1</a>');
    return `<p style="margin:0 0 16px;line-height:1.6;">${h}</p>`;
  }).join('\n');
  const foot = [
    'You are getting this because you signed up at wayofwealthcoaching.com.',
    '<a href="{{{RESEND_UNSUBSCRIBE_URL}}}">Unsubscribe</a>',
    footerAddress ? esc(footerAddress) : '',
  ].filter(Boolean).join('<br>');
  return `<div style="font-family:'Helvetica Neue',Helvetica,Arial,sans-serif;font-size:16px;color:#2D2D2D;max-width:560px;margin:0 auto;padding:8px;">\n${paras}\n<p style="margin:32px 0 0;font-size:12px;color:#888;line-height:1.5;">${foot}</p>\n</div>`;
}

function toText(body, footerAddress) {
  body = body.replace(/^## /gm, '');
  return `${body}\n\n--\nYou are getting this because you signed up at wayofwealthcoaching.com.\nUnsubscribe: {{{RESEND_UNSUBSCRIBE_URL}}}${footerAddress ? '\n' + footerAddress : ''}`;
}

// The draft Joel approved, read back from Resend. Only a finished review of Money Mondays will do.
async function approvedDraft(key, id) {
  if (!/^[0-9a-f-]{36}$/i.test(id)) throw new Error('Approving needs the id of the draft (DRAFT_ID).');
  const b = await rs(key, `/broadcasts/${id}`);
  if (!/^Review \d{4}-\d{2}-\d{2} news$/.test(b.name || '')) throw new Error('That id is not a Money Mondays draft sent to Joel.');
  if (!b.subject || !b.html || !b.text) throw new Error('The approved draft came back incomplete. Nothing was sent.');
  // The unsubscribe link must still be Resend's own blank, or every reader would get Joel's personal link.
  if (![b.html, b.text].every((x) => x.includes('{{{RESEND_UNSUBSCRIBE_URL}}}'))) throw new Error('The approved draft has no working unsubscribe link. Nothing was sent.');
  return { subject: b.subject.replace(/^\[DRAFT \w+\] /, ''), preview: b.preview_text || '', html: b.html, text: b.text };
}

async function main() {
  const resendKey = need('RESEND_API_KEY');
  if (MODE === 'approved') {
    const uk = ukParts();
    if ((await listBroadcasts(resendKey)).some((b) => b.name === `List ${uk.iso} news` && b.status !== 'draft')) { console.log('Already sent to the list today. Nothing to do.'); return; }
    const d = await approvedDraft(resendKey, process.env.DRAFT_ID || '');
    MODE = 'live';
    await deliver({ resendKey, uk, type: 'news', label: `news · approved by Joel · ${uk.weekday} ${uk.iso}`, subject: d.subject, preview: d.preview, html: d.html, text: d.text, shown: d.text });
    return;
  }
  const anthropicKey = need('ANTHROPIC_API_KEY');
  const uk = ukParts();
  const type = pickType(uk.weekday);
  if (!type) { console.log(`No list email on ${uk.weekday}.`); return; }
  if (type === 'news' && MODE === 'live') MODE = 'review'; // needs Joel's yes, see the top of this file
  const phase = type === 'fridays' || type === 'news' ? 'teach' : pickPhase(uk);
  const theme = THEMES[`${uk.year}-${String(uk.month).padStart(2, '0')}`] || DEFAULT_THEME;
  console.log(`[${new Date().toISOString()}] ${uk.weekday} ${uk.iso} · type ${type} · phase ${phase} · mode ${MODE}`);

  // Review runs are guarded too (3 Nov 2026): the Netlify timer and GitHub's backup both fire, which sent Joel 2 drafts.
  // A review started by hand may run again the same day: it only ever goes to Joel (23 Dec 2026).
  if (MODE === 'live' || (MODE === 'review' && process.env.GITHUB_EVENT_NAME !== 'workflow_dispatch')) {
    const name = MODE === 'live' ? `List ${uk.iso}` : `Review ${uk.iso}${type === 'news' ? ' news' : ''}`;
    const already = (await listBroadcasts(resendKey)).find((b) => (b.name || '') === name && b.status !== 'draft');
    if (already) { console.log('Already sent today. Nothing to do.'); return; }
  }

  let draft = null, problems = [], best = null, bestProblems = null, newsLinks = '';
  if (type === 'news') {
    // Money Mondays has its own sources, checks and repairs. No call passages go into it.
    const r = await draftNews({ apiKey: anthropicKey, model: MODEL, dateStr: uk.iso });
    draft = r.draft; bestProblems = r.problems;
    newsLinks = '\n\nWhere the news came from (only you see this):\n' + [...r.stories.map((s, i) => `${i + 1}. ${s.link}`), ...(r.background || []).map((s) => `Also read: ${s.link}`)].join('\n');
  } else {
  // Inputs.
  let shape = null;
  try { shape = await shapeReference(type); } catch (e) { console.error('Shape reference unavailable: ' + e.message); }
  console.log(shape ? `Shape reference: ${shape.date}, ${shape.body.split(/\s+/).length} words` : 'No shape reference found.');

  let passages = [], names = new Set();
  if (type !== 'post' && phase !== 'push_case') {
    try { ({ passages, names } = await recentJoelWords({ key: process.env.FATHOM_API_KEY })); } catch (e) { console.error('Fathom unavailable: ' + e.message); }
    // Plus 6 passages of his solo camera talk (5 Oct 2026), rotating by day: him explaining money in his own words.
    try { passages = passages.concat(pickTalk(6)); } catch (e) { console.error('Talk passages unavailable: ' + e.message); }
    console.log(`Joel passages: ${passages.length} (not printed: private).`);
    if (!passages.length && (type === 'fridays' || phase === 'teach')) {
      await telegram(`⏭ ${type} email for ${uk.iso} SKIPPED: no usable passages from your recent Fathom calls, and stories may only come from your own words.`);
      process.exit(1);
    }
  }

  const posts = await blogPosts();
  // 2 Nov 2026: the weekly note no longer links a blog post, so only the (switched-off) 'post' type would use one.
  const post = type === 'post' ? posts[0] : null;
  const testimonials = phase === 'push_case' ? TESTIMONIALS : [];
  for (const t of testimonials) names.delete(t.who.split(/[ ,]/)[0]);

  // No links in any list email until the offer is set (Joel, 2 Nov 2026). Any link fails the safety check.
  const allowedLinks = type === 'post' && post ? [post.url] : [];
  const sourceText = [JOEL_FACTS, ...passages.map((p) => p.text), post ? `${post.title} ${post.body}` : '', ...testimonials.map((t) => t.quote)].join('\n');

  // Draft + checks.
  // One full draft, then repairs that change ONLY what the checks flagged, starting from the best draft so far.
  // Writing a fresh email each time kept creating new problems (same fix as the blog robots, 29 Sep).
  let feedback = '';
  for (let attempt = 1; attempt <= MAX_TRIES; attempt++) {
    if (best) feedback = `\n\nHere is your previous draft. It failed these checks:\n- ${bestProblems.join('\n- ')}\n\nFix ONLY those problems. Keep every other sentence exactly as it is. Return the whole email as the same JSON.\n\n${JSON.stringify(best)}`;
    let d;
    try {
      d = await draftEmail({
        apiKey: anthropicKey, model: MODEL, maxTokens: 2200,
        system: systemPrompt(type),
        user: userPrompt({ type, phase, theme, dateStr: uk.iso, shape, passages, post, testimonials }) + feedback,
      });
    } catch (err) {
      if (/Anthropic API failed/.test(err.message)) throw err; // bad key or outage: stop and alert
      console.log(`Attempt ${attempt}: unreadable reply. Trying again.`);
      continue;
    }
    const candidate = { subject: clean(d.subject), preview: clean(d.preview), body_plain: clean(d.body_plain) };
    problems = checkDraft(candidate, {
      type, phase, allowedLinks, sourceText, blockedNames: names,
      shapeText: shape?.body || '', shapeSubject: shape?.subject || '',
      passagesText: passages.map((p) => p.text).join('\n'),
      requireJoelWords: passages.length > 0,
    });
    // At least 35% of the email from Joel's passages, every type and phase (Joel, 2 Nov 2026; same floor as LinkedIn).
    const own = passages.length ? joelShare(candidate.body_plain, passages.map((p) => p.text).join(' ')) : 0;
    if (passages.length && own < MIN_OWN) problems.push(`Too little of Joel's own words: ${Math.round(own * 100)}% of the email is from his passages (needs ${Math.round(MIN_OWN * 100)}%). Use his sentences, tidy only the filler.`);
    // Then the separate fact check (2 Nov 2026), only once the quick checks pass. A check that never finished counts as failed.
    let unbacked = 0;
    if (!problems.length && passages.length) {
      try { problems = await factCheck({ apiKey: anthropicKey, model: MODEL, facts: JOEL_FACTS, passages: passages.map((p) => p.text).join('\n\n'), email: candidate }); }
      catch (e) { if (/Anthropic API failed/.test(e.message)) throw e; problems = ['The fact check could not read its own reply. Try again.']; }
      unbacked = problems.length;
    }
    // Quoted parts can hold client names or private words, so they're blanked in the public log.
    // Fact-check problems describe private passages, so only their count is logged.
    console.log(`Attempt ${attempt}: Joel's own words ${Math.round(own * 100)}%`);
    console.log(`Attempt ${attempt}: ${unbacked ? `fact check flagged ${unbacked} line(s)` : problems.length ? problems.map((p) => p.replace(/"[^"]*"/g, '"…"').replace(/\(.*?\)/g, '(…)')).join(' | ') : 'passed all checks'}`);
    if (!problems.length) { draft = candidate; break; }
    if (!best || problems.length <= bestProblems.length) { best = candidate; bestProblems = problems; }
  }
  } // end of the letter / post / fridays path
  if (!draft) {
    await telegram(`⏭ ${type} email for ${uk.iso} SKIPPED. It failed the safety checks after several repairs:\n- ${(bestProblems || problems).join('\n- ')}\n\nNothing was sent.`);
    process.exit(1);
  }

  const label = `${type} · ${phase} · ${uk.weekday} ${uk.iso}`;
  if (MODE === 'dry') {
    await telegram(`📝 DRY RUN (nothing sent) — ${label}\n\nSubject: ${draft.subject}\nPreview: ${draft.preview}\n\n${draft.body_plain}${newsLinks}`);
    console.log('Dry run done. Draft sent to Telegram only.');
    return;
  }

  const footerAddress = process.env.DAILY_EMAIL_FOOTER_ADDRESS || '';
  await deliver({
    resendKey, uk, type, label, subject: draft.subject, preview: draft.preview,
    html: toHtml(tagListLinks(draft.body_plain), footerAddress),
    text: toText(tagListLinks(draft.body_plain), footerAddress),
    shown: `${draft.body_plain}${newsLinks}`,
  });
}

// Send to Joel only (review) or to the list (live).
async function deliver({ resendKey, uk, type, label, subject, preview, html, text, shown }) {
  const audienceId = await findOrCreateAudience(resendKey, MODE === 'review' ? 'Test' : (process.env.RESEND_AUDIENCE_NAME || 'General'));
  let syncNote = '';
  if (MODE === 'review') {
    const to = need('TEST_EMAIL');
    const have = (await listContacts(resendKey, audienceId)).some((c) => String(c.email).toLowerCase() === to.toLowerCase());
    if (!have) await addContact(resendKey, audienceId, { email: to, firstName: 'Joel' });
  } else if (process.env.MAILERLITE_API_KEY) {
    try {
      const s = await syncList({ mlKey: process.env.MAILERLITE_API_KEY, resendKey, audienceId });
      syncNote = `List sync: +${s.added} new, ${s.markedUnsub + s.mlUnsubscribed} opt-outs applied. Sendable: ${s.sendableAfterSync}.`;
    } catch (e) { syncNote = 'List sync FAILED, sent to the list as it stood. ' + e.message.slice(0, 120); }
  }
  // Resend refuses a whole broadcast if one contact is on a test domain (the 25 Sep Friday send died this way).
  // Mark any such contact unsubscribed first, so one test sign-up can never block the list again.
  if (MODE !== 'review') {
    const TEST_DOMAINS = /@(example\.(com|org|net)|test\.com|mailinator\.com|yopmail\.com|asdf\.com|a\.com|b\.com)$/i;
    let blocked = 0;
    for (const c of await listContacts(resendKey, audienceId)) {
      if (!c.unsubscribed && TEST_DOMAINS.test(String(c.email || ''))) { await setUnsubscribed(resendKey, audienceId, c.id); blocked++; }
    }
    if (blocked) syncNote += ` ${blocked} test-domain contact(s) skipped.`;
  }

  const id = await createBroadcast(resendKey, {
    audienceId,
    from: `${FROM_NAME} <${await senderEmail(resendKey)}>`,
    replyTo: 'joel@wayofwealthcoaching.com', // forwards to Joel's Gmail (Namecheap, set up 27 Sep)
    subject: (MODE === 'review' ? `[DRAFT ${uk.weekday}] ` : '') + subject,
    previewText: preview,
    html,
    text,
    name: MODE === 'review' ? `Review ${uk.iso}${type === 'news' ? ' news' : ''}` : `List ${uk.iso}${type === 'news' ? ' news' : ''}`,
  });
  await sendBroadcast(resendKey, id);
  console.log(`Broadcast sent (${MODE}).`);
  await telegram(`📧 ${MODE === 'review' ? 'DRAFT sent to you only' : 'Sent to the list'} — ${label}\n\nSubject: ${subject}\n\n${shown}\n\n${syncNote}${MODE === 'review' && type === 'news' ? `Your list gets nothing until you say yes. Draft id: ${id}` : ''}`);
}

main().catch(async (e) => {
  console.error('Fatal:', String(e.message).split(/\r?\n/)[0].slice(0, 200));
  await telegram('❌ List email FAILED: ' + e.message.slice(0, 500));
  process.exit(1);
});

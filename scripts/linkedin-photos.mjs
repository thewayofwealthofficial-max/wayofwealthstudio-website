// Photos of Joel that go on his LinkedIn posts (Joel, 10 Dec 2026: "include selfies and pictures of me ... a rotating
// roll of 10-20 pics"). Drop JPG or PNG files into scripts/linkedin-photos/. Each draft gets the photo used least
// recently, so every photo is used once before any repeats. Empty folder = text-only posts, as before.
// NOTE: this repo is public, so anything in that folder can be seen by anyone. Only add photos meant for LinkedIn.

import { readdirSync, readFileSync, existsSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
export const PHOTO_DIR = join(ROOT, 'scripts', 'linkedin-photos');
const OK = /^[\w.-]+\.(jpe?g|png)$/i;

export function listPhotos() {
  if (!existsSync(PHOTO_DIR)) return [];
  return readdirSync(PHOTO_DIR).filter((f) => OK.test(f)).sort();
}

export function isPhotoName(name) {
  return typeof name === 'string' && OK.test(name) && existsSync(join(PHOTO_DIR, name));
}

// state = scripts/state/linkedin-native.json entries; each draft records the photo it used.
export function pickPhoto(state, keep) {
  if (keep && isPhotoName(keep)) return keep; // a rewrite keeps its photo
  const photos = listPhotos();
  if (!photos.length) return null;
  const last = {};
  for (const s of state) if (s.photo) last[s.photo] = Math.max(last[s.photo] || 0, Date.parse(s.sentAt || s.date) || 0);
  const day = Math.floor(Date.now() / 864e5);
  // Never used first, then the oldest. Ties broken by a daily shuffle so new batches don't go in file-name order.
  const order = (f) => [last[f] || 0, (f.length * 31 + f.charCodeAt(0) * 7 + day) % 97];
  return photos.slice().sort((a, b) => { const [x1, y1] = order(a), [x2, y2] = order(b); return x1 - x2 || y1 - y2; })[0];
}

export function photoBytes(name) {
  return readFileSync(join(PHOTO_DIR, name));
}

export function photoType(name) {
  return /\.png$/i.test(name) ? 'image/png' : 'image/jpeg';
}

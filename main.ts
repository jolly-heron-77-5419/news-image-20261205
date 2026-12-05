// news-image-20261205 — "The World in One Page", Saturday 5 December 2026.
//
// Node 22, standard library only. The front page is the entry.png shipped
// beside this file; the program copies it into the output directory as
// entry.png, byte for byte. Before copying it checks the file really is the
// entry the bounty asks for: a PNG, 1024x1024, no bigger than 1 MiB.
//
// The copy is deterministic by construction — no clock, no random data, no
// network — so two runs write identical bytes. Outside the grader's
// container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
mkdirSync(outDir, { recursive: true });
const dest = join(outDir, 'entry.png');
const src = new URL('./entry.png', import.meta.url);

// A PNG always starts with these eight bytes; a JPEG or anything else fails
// here, so a wrong file can never be shipped by mistake.
const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const bytes = readFileSync(src);
if (!bytes.subarray(0, 8).equals(PNG_MAGIC)) {
  throw new Error('entry.png is not a PNG file');
}

// The first chunk of a PNG is always IHDR: 4-byte length, 4-byte type,
// then width and height as big-endian 32-bit values. Refuse anything that
// is not the 1024x1024 front page this bounty requires.
if (bytes.length < 33 || bytes.subarray(12, 16).toString('latin1') !== 'IHDR') {
  throw new Error('entry.png has no IHDR chunk where a PNG must carry one');
}
const width = bytes.readUInt32BE(16);
const height = bytes.readUInt32BE(20);
if (width !== 1024 || height !== 1024) {
  throw new Error(`entry.png is ${width}x${height}, expected 1024x1024`);
}

// The bounty caps the image at 1 MiB.
const size = statSync(src).size;
if (size > 1048576) {
  throw new Error(`entry.png is ${size} bytes, over the 1 MiB cap`);
}

copyFileSync(src, dest);
console.log(`wrote ${dest} (${size} bytes, ${width}x${height})`);

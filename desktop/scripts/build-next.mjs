#!/usr/bin/env node
/**
 * Membangun kedua aplikasi Next.js (client & admin) dalam mode standalone
 * untuk dibundel ke dalam aplikasi desktop Electron.
 *
 * Output:
 *   desktop/next-apps/client/server.js  (+ node_modules minimal, .next/static)
 *   desktop/next-apps/admin/server.js   (+ node_modules minimal, .next/static)
 *
 * Kedua build tidak memerlukan DATABASE_URL: pool PostgreSQL dibuat lazy
 * saat request pertama tiba (lihat src/lib/db.js).
 */

import { execFile } from 'node:child_process';
import { cp, mkdir, rm, stat } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { promisify } from 'node:util';

const run = promisify(execFile);
const scriptDir = path.dirname(fileURLToPath(import.meta.url));
const repoRoot = path.resolve(scriptDir, '..', '..');
const desktopRoot = path.join(repoRoot, 'desktop');
const outputRoot = path.join(desktopRoot, 'next-apps');

const APPS = [
  { key: 'client', dir: 'ps-rental-client', label: 'Portal Pelanggan' },
  { key: 'admin', dir: 'ps-rental-admin', label: 'Admin / Back-Office' },
];

async function pathExists(target) {
  try {
    await stat(target);
    return true;
  } catch {
    return false;
  }
}

async function buildApp(app) {
  const appDir = path.join(repoRoot, app.dir);
  const standaloneDir = path.join(appDir, '.next', 'standalone');
  const staticSource = path.join(appDir, '.next', 'static');
  const publicSource = path.join(appDir, 'public');

  console.log(`\n[${app.label}] menghapus build sebelumnya…`);
  await rm(path.join(appDir, '.next'), { recursive: true, force: true });
  await rm(path.join(outputRoot, app.key), { recursive: true, force: true });

  console.log(`[${app.label}] next build (output: standalone)…`);
  const npmCommand = process.platform === 'win32' ? 'npm.cmd' : 'npm';
  await run(npmCommand, ['run', 'build'], {
    cwd: appDir,
    env: {
      ...process.env,
      NEXT_OUTPUT: 'standalone',
      NEXT_TELEMETRY_DISABLED: '1',
    },
    maxBuffer: 128 * 1024 * 1024,
  });

  if (!(await pathExists(standaloneDir))) {
    throw new Error(`Build ${app.label} tidak menghasilkan .next/standalone.`);
  }

  // Next standalone tidak menyalin static/public; salin manual.
  await mkdir(path.join(standaloneDir, '.next', 'static'), { recursive: true });
  await cp(staticSource, path.join(standaloneDir, '.next', 'static'), { recursive: true });
  if (await pathExists(publicSource)) {
    await cp(publicSource, path.join(standaloneDir, 'public'), { recursive: true });
  }

  const destination = path.join(outputRoot, app.key);
  await mkdir(path.dirname(destination), { recursive: true });
  await cp(standaloneDir, destination, { recursive: true });

  const serverFile = path.join(destination, 'server.js');
  if (!(await pathExists(serverFile))) {
    throw new Error(`Hasil build ${app.label} tidak berisi server.js.`);
  }
  console.log(`[${app.label}] berhasil → ${path.relative(repoRoot, destination)}`);
}

await mkdir(outputRoot, { recursive: true });
for (const app of APPS) {
  await buildApp(app);
}
console.log('\nSemua build standalone selesai. Jalankan `npm run dev` di folder desktop untuk membuka aplikasi.');

/**
 * Launcher aplikasi desktop portabel.
 *
 * Menjalankan dua server Next.js standalone (client + admin) di bawah Deno,
 * membuka halaman konfigurasi jika DATABASE_URL belum ada, lalu membuka
 * portal pelanggan di browser default.
 *
 * Dibundel bersama deno.exe (Windows) atau deno (Linux/macOS).
 */

import { join } from 'node:path';

const dir = import.meta.dirname;
const configPath = join(dir, 'config.json');
const CLIENT_PORT = 3000;
const ADMIN_PORT = 3001;
const CONFIG_PORT = 3900;

const children = new Set();
let shuttingDown = false;

function delay(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

function defaultConfig() {
  return {
    databaseUrl: '',
    authSecret: '',
    supabaseUrl: '',
    anonKey: '',
    serviceRoleKey: '',
    updatedAt: null,
  };
}

function normalize(input = {}) {
  return {
    databaseUrl: String(input.databaseUrl ?? '').trim(),
    authSecret: String(input.authSecret ?? '').trim(),
    supabaseUrl: String(input.supabaseUrl ?? '').trim(),
    anonKey: String(input.anonKey ?? '').trim(),
    serviceRoleKey: String(input.serviceRoleKey ?? '').trim(),
    updatedAt: input.updatedAt || null,
  };
}

function readConfig() {
  try {
    return normalize(JSON.parse(Deno.readTextFileSync(configPath)));
  } catch {
    return defaultConfig();
  }
}

function hasDatabaseConfig(config) {
  return /^postgres(ql)?:\/\/\S+/i.test(config.databaseUrl || '');
}

function spawnProcess(command, args, options = {}) {
  const child = new Deno.Command(command, {
    args,
    cwd: dir,
    stdout: 'inherit',
    stderr: 'inherit',
    ...options,
  }).spawn();
  children.add(child);
  child.status.then(
    () => children.delete(child),
    () => children.delete(child),
  );
  return child;
}

async function waitForPort(port, timeoutMs = 25000) {
  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline) {
    try {
      const socket = await Deno.connect({ hostname: '127.0.0.1', port });
      socket.close();
      return true;
    } catch {
      await delay(200);
    }
  }
  return false;
}

async function openBrowser(url) {
  try {
    if (Deno.build.os === 'windows') {
      await new Deno.Command('cmd', ['/c', 'start', '', url]).output();
    } else if (Deno.build.os === 'darwin') {
      await new Deno.Command('open', [url]).output();
    } else {
      await new Deno.Command('xdg-open', [url]).output();
    }
  } catch {
    /* pengguna tetap bisa membuka URL secara manual */
  }
}

async function runConfigScreen() {
  console.log('Konfigurasi belum ada. Membuka halaman pengaturan…');
  const server = spawnProcess(Deno.execPath(), ['run', '--allow-all', 'config-server.js']);
  const ready = await waitForPort(CONFIG_PORT, 10000);
  if (!ready) {
    console.error('Server konfigurasi gagal berjalan.');
    server.kill();
    Deno.exit(1);
  }
  await openBrowser(`http://127.0.0.1:${CONFIG_PORT}/`);
  await server.status;
  const config = readConfig();
  if (!hasDatabaseConfig(config)) {
    console.error('DATABASE_URL masih kosong; konfigurasi dibatalkan.');
    Deno.exit(1);
  }
}

async function runServers() {
  const config = readConfig();
  const baseEnv = {
    ...Deno.env.toObject(),
    NODE_ENV: 'production',
    NEXT_TELEMETRY_DISABLED: '1',
    HOSTNAME: '127.0.0.1',
    DATABASE_URL: config.databaseUrl,
    AUTH_SECRET: config.authSecret || '',
  };

  const client = spawnProcess(Deno.execPath(), [
    'run',
    '--unstable-detect-cjs',
    '--allow-all',
    join(dir, 'next', 'client', 'server.js'),
  ], { env: { ...baseEnv, PORT: String(CLIENT_PORT) } });

  const admin = spawnProcess(Deno.execPath(), [
    'run',
    '--unstable-detect-cjs',
    '--allow-all',
    join(dir, 'next', 'admin', 'server.js'),
  ], { env: { ...baseEnv, PORT: String(ADMIN_PORT) } });

  const [clientReady, adminReady] = await Promise.all([
    waitForPort(CLIENT_PORT),
    waitForPort(ADMIN_PORT),
  ]);
  if (!clientReady || !adminReady) {
    console.error('Salah satu server gagal berjalan. Lihat log di atas.');
    for (const child of children) {
      try {
        child.kill('SIGTERM');
      } catch {
        /* ignore */
      }
    }
    Deno.exit(1);
  }

  console.log(`Aplikasi siap — pelanggan http://127.0.0.1:${CLIENT_PORT}/ · admin http://127.0.0.1:${ADMIN_PORT}/login`);
  await openBrowser(`http://127.0.0.1:${CLIENT_PORT}/`);

  // Bertahan selama salah satu server hidup; saat ditutup, hilangkan yang lain.
  await Promise.race([client.status, admin.status]);
  for (const child of children) {
    try {
      child.kill('SIGTERM');
    } catch {
      /* ignore */
    }
  }
}

for (const signal of ['SIGINT', 'SIGTERM']) {
  try {
    Deno.addSignalListener(signal, () => {
      if (shuttingDown) return;
      shuttingDown = true;
      for (const child of children) {
        try {
          child.kill('SIGTERM');
        } catch {
          /* ignore */
        }
      }
      Deno.exit(0);
    });
  } catch {
    /* signal tidak didukung di platform ini */
  }
}

const config = readConfig();
if (!hasDatabaseConfig(config)) {
  await runConfigScreen();
}
await runServers();

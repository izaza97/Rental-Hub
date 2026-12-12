'use strict';

/**
 * PS Rental Hub — jendela desktop (Electron) untuk dua aplikasi Next.js
 * yang ada di repositori:
 *
 *   • Portal Pelanggan  → http://127.0.0.1:<port-client>/
 *   • Admin/Back-Office → http://127.0.0.1:<port-admin>/login
 *
 * Kedua aplikasi Next.js sudah dibangun sebagai standalone server
 * (`desktop/next-apps/<app>/server.js`) oleh `npm run build:next`.
 * Electron menjalankan server itu sebagai proses Node (ELECTRON_RUN_AS_NODE)
 * lalu menampilkan hasilnya dalam jendela native.
 *
 * Koneksi database Supabase dikonfigurasi pengguna pada layar pertama dan
 * disimpan di config.json di userData (tidak pernah di-commit / dibundel).
 */

const { app, BrowserWindow, Menu, ipcMain, shell } = require('electron');
const { spawn } = require('child_process');
const http = require('http');
const net = require('net');
const fs = require('fs');
const fsp = require('fs/promises');
const path = require('path');

const APP_NAME = 'PS Rental Hub';
const APP_ID = 'id.unindra.psrentalhub';
const CLIENT_PREFERRED_PORT = 3000;
const ADMIN_PREFERRED_PORT = 3001;
const STARTUP_TIMEOUT_MS = 25000;
const MAX_LOG_LINES = 300;

app.setName(APP_NAME);
app.setAppUserModelId(APP_ID);

const isDev = !app.isPackaged;
const NEXT_ROOT = isDev
  ? path.join(__dirname, '..', 'next-apps')
  : path.join(process.resourcesPath, 'next');
const CLIENT_SERVER = path.join(NEXT_ROOT, 'client', 'server.js');
const ADMIN_SERVER = path.join(NEXT_ROOT, 'admin', 'server.js');

const DEFAULT_CONFIG = {
  databaseUrl: '',
  authSecret: '',
  supabaseUrl: '',
  anonKey: '',
  serviceRoleKey: '',
  updatedAt: null,
};

let mainWindow = null;
let adminWindow = null;
let configWindow = null;
let configWindowMode = null;
let errorWindow = null;
let servers = new Map();
let currentPorts = { client: null, admin: null };
let startingPromise = null;

/* ------------------------------------------------------------------ *
 * Jalur & log
 * ------------------------------------------------------------------ */

const userDataDir = () => app.getPath('userData');
const configPath = () => path.join(userDataDir(), 'config.json');
const logsDir = () => path.join(userDataDir(), 'logs');

function appLog(message) {
  const line = `[${new Date().toISOString()}] ${message}`;
  try {
    process.stdout.write(`${line}\n`);
  } catch {
    /* ignore */
  }
  fsp.mkdir(logsDir(), { recursive: true })
    .then(() => fsp.appendFile(path.join(logsDir(), 'desktop.log'), `${line}\n`))
    .catch(() => {});
}

async function appendServerLog(name, text) {
  try {
    await fsp.mkdir(logsDir(), { recursive: true });
    await fsp.appendFile(path.join(logsDir(), `${name}.log`), text);
  } catch {
    /* logging tidak boleh menghentikan aplikasi */
  }
}

/* ------------------------------------------------------------------ *
 * Konfigurasi
 * ------------------------------------------------------------------ */

function normalizeConfig(input = {}) {
  return {
    databaseUrl: String(input.databaseUrl ?? '').trim(),
    authSecret: String(input.authSecret ?? '').trim(),
    supabaseUrl: String(input.supabaseUrl ?? '').trim(),
    anonKey: String(input.anonKey ?? '').trim(),
    serviceRoleKey: String(input.serviceRoleKey ?? '').trim(),
    updatedAt: input.updatedAt || null,
  };
}

async function loadConfigFile() {
  try {
    const raw = await fsp.readFile(configPath(), 'utf8');
    return normalizeConfig(JSON.parse(raw));
  } catch {
    return null;
  }
}

async function writeConfigFile(config) {
  await fsp.mkdir(userDataDir(), { recursive: true });
  const tmp = `${configPath()}.tmp`;
  await fsp.writeFile(tmp, `${JSON.stringify(config, null, 2)}\n`, { mode: 0o600 });
  await fsp.rename(tmp, configPath());
  try {
    await fsp.chmod(configPath(), 0o600);
  } catch {
    /* on some filesystems chmod is a no-op */
  }
}

function validateConfig(config) {
  const errors = [];
  if (!config.databaseUrl) {
    errors.push('DATABASE_URL wajib diisi — salin connection string Supabase dari Settings → Database.');
  } else if (!/^postgres(ql)?:\/\/\S+/i.test(config.databaseUrl)) {
    errors.push('DATABASE_URL harus diawali postgres:// atau postgresql://.');
  }
  return errors;
}

function parseEnvFile(text) {
  const values = {};
  for (const line of String(text).split(/\r?\n/)) {
    const match = line.match(/^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)\s*$/);
    if (!match) continue;
    let value = match[2].trim();
    if (
      (value.startsWith('"') && value.endsWith('"')) ||
      (value.startsWith("'") && value.endsWith("'"))
    ) {
      value = value.slice(1, -1);
    }
    values[match[1]] = value;
  }
  return values;
}

async function readEnvCandidates() {
  const candidates = [];
  if (isDev) {
    candidates.push(path.join(__dirname, '..', '..', '.env.local'));
    candidates.push(path.join(__dirname, '..', '.env.local'));
  }
  const found = {};
  for (const file of candidates) {
    try {
      const values = parseEnvFile(await fsp.readFile(file, 'utf8'));
      if (values.DATABASE_URL) found.databaseUrl = values.DATABASE_URL;
      if (values.AUTH_SECRET) found.authSecret = values.AUTH_SECRET;
      if (values.NEXT_PUBLIC_SUPABASE_URL) found.supabaseUrl = values.NEXT_PUBLIC_SUPABASE_URL;
      if (values.NEXT_PUBLIC_SUPABASE_ANON_KEY) found.anonKey = values.NEXT_PUBLIC_SUPABASE_ANON_KEY;
      if (values.SUPABASE_SERVICE_ROLE_KEY) found.serviceRoleKey = values.SUPABASE_SERVICE_ROLE_KEY;
    } catch {
      /* file opsional */
    }
  }
  return found;
}

/* ------------------------------------------------------------------ *
 * Port & proses server
 * ------------------------------------------------------------------ */

function isPortFree(port) {
  return new Promise((resolve) => {
    const probe = net.createServer();
    probe.unref();
    probe.once('error', () => resolve(false));
    probe.listen({ host: '127.0.0.1', port }, () => probe.close(() => resolve(true)));
  });
}

async function findAvailablePort(preferred) {
  for (let offset = 0; offset < 30; offset += 1) {
    const candidate = preferred + offset;
    if (await isPortFree(candidate)) return candidate;
  }
  throw new Error(`Tidak bisa mencari port bebas untuk server (mulai dari ${preferred}).`);
}

function waitForPort(port, timeoutMs) {
  const deadline = Date.now() + timeoutMs;
  return new Promise((resolve, reject) => {
    let settled = false;
    const attempt = () => {
      if (settled) return;
      const socket = net.connect({ host: '127.0.0.1', port });
      const finish = (connected) => {
        socket.destroy();
        if (settled) return;
        if (connected) {
          settled = true;
          resolve();
        } else if (Date.now() >= deadline) {
          settled = true;
          reject(new Error(`Server tidak merespons di port ${port} dalam ${Math.round(timeoutMs / 1000)} detik.`));
        } else {
          setTimeout(attempt, 250);
        }
      };
      socket.once('connect', () => finish(true));
      socket.once('error', () => finish(false));
      socket.once('timeout', () => finish(false));
      socket.setTimeout(1500);
    };
    attempt();
  });
}

async function startOne(key, { name, serverPath, preferredPort, config }) {
  if (servers.has(key)) return servers.get(key).port;
  if (!fs.existsSync(serverPath)) {
    throw new Error(`File server tidak ditemukan: ${serverPath}. Jalankan build Next.js terlebih dahulu.`);
  }

  const port = await findAvailablePort(preferredPort);
  const entry = {
    key,
    name,
    port,
    child: null,
    logs: [],
    logFile: path.join(logsDir(), `${name}.log`),
  };

  const child = spawn(process.execPath, [serverPath], {
    cwd: path.dirname(serverPath),
    env: {
      ...process.env,
      ELECTRON_RUN_AS_NODE: '1',
      NODE_ENV: 'production',
      PORT: String(port),
      HOSTNAME: '127.0.0.1',
      NEXT_TELEMETRY_DISABLED: '1',
      DATABASE_URL: config.databaseUrl || '',
      AUTH_SECRET: config.authSecret || '',
    },
    stdio: ['ignore', 'pipe', 'pipe'],
    windowsHide: true,
  });
  entry.child = child;
  servers.set(key, entry);

  const pushLine = (chunk) => {
    for (const line of String(chunk).split(/\r?\n/)) {
      if (!line.trim()) continue;
      entry.logs.push(line);
      if (entry.logs.length > MAX_LOG_LINES) entry.logs.shift();
      void appendServerLog(name, `${line}\n`);
    }
  };
  child.stdout?.setEncoding('utf8');
  child.stderr?.setEncoding('utf8');
  child.stdout?.on('data', pushLine);
  child.stderr?.on('data', pushLine);

  let exitReject;
  const exited = new Promise((_resolve, reject) => {
    exitReject = reject;
  });
  exited.catch(() => {});
  child.once('exit', (code, signal) => {
    const detail = `code ${code}${signal ? ` (signal ${signal})` : ''}`;
    pushLine(`[process exited: ${detail}]`);
    if (servers.get(key) === entry) servers.delete(key);
    exitReject(new Error(`Server ${name} keluar sebelum siap (${detail}). Lihat log aplikasi.`));
  });
  child.once('error', (err) => {
    pushLine(`[spawn error] ${err.message}`);
    exitReject(new Error(`Tidak bisa menjalankan server ${name}: ${err.message}`));
  });

  await Promise.race([waitForPort(port, STARTUP_TIMEOUT_MS), exited]);
  appLog(`Server ${name} siap di port ${port}`);
  return port;
}

function stopServers() {
  for (const entry of servers.values()) {
    try {
      entry.child?.kill('SIGTERM');
    } catch {
      /* ignore */
    }
  }
  servers.clear();
  currentPorts = { client: null, admin: null };
}

async function startServers() {
  if (startingPromise) return startingPromise;
  startingPromise = (async () => {
    const config = (await loadConfigFile()) || DEFAULT_CONFIG;
    if (!config.databaseUrl) throw new Error('Konfigurasi DATABASE_URL belum lengkap.');
    stopServers();
    await new Promise((resolve) => setTimeout(resolve, 150));
    try {
      const [clientPort, adminPort] = await Promise.all([
        startOne('client', { name: 'client', serverPath: CLIENT_SERVER, preferredPort: CLIENT_PREFERRED_PORT, config }),
        startOne('admin', { name: 'admin', serverPath: ADMIN_SERVER, preferredPort: ADMIN_PREFERRED_PORT, config }),
      ]);
      currentPorts = { client: clientPort, admin: adminPort };
      appLog(`Kedua server siap: pelanggan ${clientPort}, admin ${adminPort}`);
      return currentPorts;
    } catch (error) {
      stopServers();
      throw error;
    }
  })();
  try {
    return await startingPromise;
  } finally {
    startingPromise = null;
  }
}

function checkHealth(port) {
  return new Promise((resolve) => {
    const request = http.get({ host: '127.0.0.1', port, path: '/api/health', timeout: 3000 }, (response) => {
      let body = '';
      response.on('data', (chunk) => {
        body += chunk;
      });
      response.on('end', () => {
        let ok = false;
        try {
          ok = Boolean(JSON.parse(body).ok);
        } catch {
          ok = false;
        }
        resolve({ status: response.statusCode || 0, ok });
      });
    });
    request.on('timeout', () => {
      request.destroy();
      resolve({ status: 0, ok: false });
    });
    request.on('error', () => resolve({ status: 0, ok: false }));
  });
}

/* ------------------------------------------------------------------ *
 * Jendela aplikasi
 * ------------------------------------------------------------------ */

function createAppWindow({ url, title }) {
  const origin = new URL(url).origin;
  const win = new BrowserWindow({
    width: 1360,
    height: 900,
    minWidth: 960,
    minHeight: 640,
    title,
    show: false,
    backgroundColor: '#0f172a',
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: true,
    },
  });

  win.webContents.setWindowOpenHandler(({ url: target }) => {
    try {
      if (new URL(target).origin === origin) return { action: 'allow' };
    } catch {
      /* URL tidak valid */
    }
    if (/^https?:\/\//i.test(target)) {
      void shell.openExternal(target);
    }
    return { action: 'deny' };
  });

  win.webContents.on('did-fail-load', (_event, code, description, validatedUrl) => {
    if (code === -3) return; // ERR_ABORTED adalah navigasi normal
    appLog(`did-fail-load (${validatedUrl}): ${code} ${description}`);
  });

  win.once('ready-to-show', () => win.show());
  win.loadURL(url);
  return win;
}

function openClientWindow() {
  if (mainWindow && !mainWindow.isDestroyed()) {
    mainWindow.show();
    mainWindow.focus();
    return;
  }
  if (!currentPorts.client) return;
  mainWindow = createAppWindow({
    url: `http://127.0.0.1:${currentPorts.client}/`,
    title: 'PS Rental Hub — Portal Pelanggan',
  });
  mainWindow.once('closed', () => {
    mainWindow = null;
  });
}

function openAdminWindow() {
  if (adminWindow && !adminWindow.isDestroyed()) {
    adminWindow.show();
    adminWindow.focus();
    return;
  }
  if (!currentPorts.admin) return;
  adminWindow = createAppWindow({
    url: `http://127.0.0.1:${currentPorts.admin}/login`,
    title: 'PS Rental Hub — Admin / Back-Office',
  });
  adminWindow.once('closed', () => {
    adminWindow = null;
  });
}

function reloadAppWindows() {
  if (!currentPorts.client) return;
  if (mainWindow && !mainWindow.isDestroyed()) {
    mainWindow.loadURL(`http://127.0.0.1:${currentPorts.client}/`);
  }
  if (adminWindow && !adminWindow.isDestroyed()) {
    adminWindow.loadURL(`http://127.0.0.1:${currentPorts.admin}/login`);
  }
}

function openConfigWindow(mode = 'setup') {
  if (configWindow && !configWindow.isDestroyed()) {
    configWindow.show();
    configWindow.focus();
    if (configWindowMode !== mode) {
      configWindowMode = mode;
      configWindow.loadFile(path.join(__dirname, 'config.html'), { query: { mode } });
    }
    return;
  }

  configWindowMode = mode;
  const win = new BrowserWindow({
    width: 820,
    height: 920,
    minWidth: 700,
    minHeight: 760,
    show: false,
    backgroundColor: '#0b1220',
    title: mode === 'setup' ? 'Pengaturan Awal — PS Rental Hub' : 'Pengaturan Koneksi — PS Rental Hub',
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: true,
    },
  });
  win.once('ready-to-show', () => win.show());
  win.loadFile(path.join(__dirname, 'config.html'), { query: { mode } });
  win.on('closed', () => {
    // Jika jendela ditutup karena konfigurasi berhasil disimpan, configWindow
    // sudah dikosongkan dan jendela aplikasi baru sedang dibuka.
    if (configWindow !== win) return;
    configWindow = null;
    if (mode === 'setup' && !mainWindow && !adminWindow && !errorWindow) {
      app.quit();
    }
  });
  configWindow = win;
}

function showErrorWindow(error) {
  const message = String(error?.message || error);
  if (errorWindow && !errorWindow.isDestroyed()) {
    errorWindow.close();
  }
  const win = new BrowserWindow({
    width: 760,
    height: 760,
    minWidth: 640,
    minHeight: 620,
    show: false,
    backgroundColor: '#0b1220',
    title: 'PS Rental Hub — gagal memulai',
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: true,
    },
  });
  win.once('ready-to-show', () => win.show());
  win.loadFile(path.join(__dirname, 'error.html'), { query: { message, logs: logsDir() } });
  win.on('closed', () => {
    if (errorWindow === win) errorWindow = null;
  });
  errorWindow = win;
}

async function restartServers() {
  try {
    await startServers();
    reloadAppWindows();
    if (!mainWindow || mainWindow.isDestroyed()) openClientWindow();
  } catch (error) {
    appLog(`Gagal memulai ulang server: ${error.message}`);
    showErrorWindow(error);
  }
}

/* ------------------------------------------------------------------ *
 * Menu & siklus aplikasi
 * ------------------------------------------------------------------ */

function buildMenu() {
  const isMac = process.platform === 'darwin';
  const template = [
    ...(isMac
      ? [{ label: APP_NAME, submenu: [{ role: 'about' }, { type: 'separator' }, { role: 'quit' }] }]
      : []),
    {
      label: 'Peralihan',
      submenu: [
        { label: 'Portal Pelanggan', accelerator: 'CmdOrCtrl+1', click: () => openClientWindow() },
        { label: 'Admin / Back-Office', accelerator: 'CmdOrCtrl+2', click: () => openAdminWindow() },
        { type: 'separator' },
        { label: 'Pengaturan Koneksi…', accelerator: 'CmdOrCtrl+Comma', click: () => openConfigWindow('settings') },
      ],
    },
    {
      label: 'Server',
      submenu: [
        { label: 'Mulai Ulang Server', click: () => void restartServers() },
        { label: 'Buka Folder Log', click: () => void shell.openPath(logsDir()) },
      ],
    },
    {
      label: 'Bantuan',
      submenu: [
        {
          label: 'Panduan Koneksi Supabase',
          click: () => void shell.openExternal('https://supabase.com/docs/guides/database/connecting-to-postgres'),
        },
        {
          label: 'Dokumentasi Proyek',
          click: () => void shell.openExternal('https://github.com/izaza97/Rental-Hub/blob/main/DEPLOYMENT-VERCEL.md'),
        },
        { type: 'separator' },
        { label: `Versi ${app.getVersion()}`, enabled: false },
      ],
    },
  ];
  Menu.setApplicationMenu(Menu.buildFromTemplate(template));
}

function hasBuild() {
  return fs.existsSync(CLIENT_SERVER) && fs.existsSync(ADMIN_SERVER);
}

/* ------------------------------------------------------------------ *
 * IPC
 * ------------------------------------------------------------------ */

ipcMain.handle('config:load', async () => {
  const config = (await loadConfigFile()) || DEFAULT_CONFIG;
  return {
    ...config,
    configPath: configPath(),
    ports: currentPorts,
    running: servers.size > 0,
    buildReady: hasBuild(),
    envHint: isDev ? await readEnvCandidates() : {},
  };
});

ipcMain.handle('config:save', async (_event, payload) => {
  const config = normalizeConfig(payload);
  const errors = validateConfig(config);
  if (!hasBuild()) {
    errors.unshift('Build Next.js belum tersedia. Jalankan `npm run build:next` di folder desktop (mode pengembangan).');
  }
  if (errors.length) return { ok: false, errors };

  try {
    config.updatedAt = new Date().toISOString();
    await writeConfigFile(config);
    const ports = await startServers();
    const health = {
      client: await checkHealth(ports.client),
      admin: await checkHealth(ports.admin),
    };
    // Pada layar pengaturan awal, tutup jendela itu agar aplikasi langsung terbuka.
    // Pada pengaturan lanjutan, biarkan jendela tetap terbuka untuk melihat status.
    if (configWindow && configWindowMode === 'setup' && !configWindow.isDestroyed()) {
      configWindow.close();
      configWindow = null;
    }
    if (!mainWindow || mainWindow.isDestroyed()) openClientWindow();
    else reloadAppWindows();
    return { ok: true, ports, health };
  } catch (error) {
    appLog(`Gagal menyimpan konfigurasi: ${error.message}`);
    return { ok: false, errors: [error.message] };
  }
});

ipcMain.handle('app:version', () => app.getVersion());

ipcMain.handle('app:open-logs', async () => {
  await fsp.mkdir(logsDir(), { recursive: true }).catch(() => {});
  return shell.openPath(logsDir());
});

ipcMain.handle('app:open-settings', () => {
  if (errorWindow && !errorWindow.isDestroyed()) errorWindow.close();
  openConfigWindow('settings');
});

ipcMain.handle('app:restart', () => {
  stopServers();
  app.relaunch();
  app.exit(0);
});

ipcMain.handle('shell:open-external', (_event, url) => {
  if (typeof url === 'string' && /^https?:\/\//i.test(url)) {
    return shell.openExternal(url);
  }
  return false;
});

/* ------------------------------------------------------------------ *
 * Startup
 * ------------------------------------------------------------------ */

const gotLock = app.requestSingleInstanceLock();
if (!gotLock) {
  app.quit();
} else {
  app.on('second-instance', () => {
    if (mainWindow && !mainWindow.isDestroyed()) {
      mainWindow.show();
      mainWindow.focus();
    }
  });

  app.whenReady().then(async () => {
    await fsp.mkdir(logsDir(), { recursive: true }).catch(() => {});
    buildMenu();

    const config = await loadConfigFile();
    if (!config || !config.databaseUrl) {
      appLog('Tidak ada konfigurasi; membuka layar pengaturan awal.');
      openConfigWindow('setup');
      return;
    }

    try {
      await startServers();
      openClientWindow();
    } catch (error) {
      appLog(`Gagal memulai: ${error.message}`);
      showErrorWindow(error);
    }
  }).catch((error) => {
    appLog(`Gagal inisialisasi aplikasi: ${error?.message || error}`);
    app.quit();
  });

  app.on('before-quit', () => {
    stopServers();
  });

  app.on('window-all-closed', () => {
    if (process.platform !== 'darwin') app.quit();
  });

  app.on('activate', () => {
    if (process.platform !== 'darwin') return;
    if (mainWindow || adminWindow || configWindow || errorWindow) return;
    const config = fs.existsSync(configPath());
    if (config) {
      void startServers().then(() => openClientWindow()).catch(() => {});
    }
  });
}

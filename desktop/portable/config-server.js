/**
 * Server konfigurasi kecil untuk bundle portabel.
 * Serve halaman config.html dan menerima POST /config.
 * Setelah konfigurasi tersimpan, server keluar agar launcher bisa
 * memicu server Next.js.
 */

import { join } from 'node:path';

const dir = import.meta.dirname;
const configPath = join(dir, 'config.json');
const htmlPath = join(dir, 'config.html');
const PORT = 3900;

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

function validate(config) {
  const errors = [];
  if (!config.databaseUrl) {
    errors.push('DATABASE_URL wajib diisi — salin connection string Supabase dari Settings → Database.');
  } else if (!/^postgres(ql)?:\/\/\S+/i.test(config.databaseUrl)) {
    errors.push('DATABASE_URL harus diawali postgres:// atau postgresql://.');
  }
  return errors;
}

function readConfig() {
  try {
    return normalize(JSON.parse(Deno.readTextFileSync(configPath)));
  } catch {
    return defaultConfig();
  }
}

Deno.serve({ hostname: '127.0.0.1', port: PORT }, async (request) => {
  const url = new URL(request.url);

  if (request.method === 'POST' && url.pathname === '/config') {
    try {
      const payload = await request.json();
      const config = normalize(payload);
      const errors = validate(config);
      if (errors.length) {
        return new Response(JSON.stringify({ ok: false, errors }), {
          status: 400,
          headers: { 'Content-Type': 'application/json; charset=utf-8' },
        });
      }
      config.updatedAt = new Date().toISOString();
      await Deno.writeTextFile(configPath, `${JSON.stringify(config, null, 2)}\n`);
      const response = new Response(JSON.stringify({ ok: true }), {
        headers: { 'Content-Type': 'application/json; charset=utf-8' },
      });
      setTimeout(() => Deno.exit(0), 350);
      return response;
    } catch (error) {
      return new Response(JSON.stringify({ ok: false, errors: [String(error?.message || error)] }), {
        status: 400,
        headers: { 'Content-Type': 'application/json; charset=utf-8' },
      });
    }
  }

  if (request.method === 'GET' && (url.pathname === '/' || url.pathname === '/index.html')) {
    try {
      const html = await Deno.readTextFile(htmlPath);
      return new Response(html, { headers: { 'Content-Type': 'text/html; charset=utf-8' } });
    } catch {
      return new Response('config.html tidak ditemukan.', { status: 500 });
    }
  }

  if (request.method === 'GET' && url.pathname === '/config') {
    return new Response(JSON.stringify({ ...readConfig(), configPath }), {
      headers: { 'Content-Type': 'application/json; charset=utf-8' },
    });
  }

  return new Response('Not found', { status: 404 });
});

console.log(`PS Rental Hub — konfigurasi: http://127.0.0.1:${PORT}/`);

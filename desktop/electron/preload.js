'use strict';

/**
 * Jembatan minimal antara renderer (halaman konfigurasi) dan proses utama.
 * Context isolation aktif; renderer tidak mendapat akses Node langsung.
 */
const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld(
  'desktopBridge',
  Object.freeze({
    loadConfig: () => ipcRenderer.invoke('config:load'),
    saveConfig: (config) => ipcRenderer.invoke('config:save', config),
    restart: () => ipcRenderer.invoke('app:restart'),
    openLogs: () => ipcRenderer.invoke('app:open-logs'),
    openSettings: () => ipcRenderer.invoke('app:open-settings'),
    openExternal: (url) => ipcRenderer.invoke('shell:open-external', url),
    version: () => ipcRenderer.invoke('app:version'),
  }),
);

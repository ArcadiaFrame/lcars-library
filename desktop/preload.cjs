// Only the app's own setup page (a local file) gets this bridge. Pages from the
// Library server never see it.
const { contextBridge, ipcRenderer } = require('electron');

if (location.protocol === 'file:') {
  contextBridge.exposeInMainWorld('lcars', {
    getSettings: () => ipcRenderer.invoke('lcars:get-settings'),
    chooseFolder: () => ipcRenderer.invoke('lcars:choose-folder'),
    connect: (s) => ipcRenderer.invoke('lcars:connect', s),
    onStatus: (fn) => ipcRenderer.on('lcars:status', (_e, m) => fn(m))
  });
}

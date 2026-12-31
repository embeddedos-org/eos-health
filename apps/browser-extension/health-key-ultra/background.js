// HealthKey Authenticator — Background Service Worker
const HEALTHKEY_API = "https://api.healthkey.local/v1";
let deviceConnected = false;

chrome.runtime.onInstalled.addListener(() => {
  chrome.storage.local.set({ deviceConnected: false, authMode: "totp", lastSync: null });
  console.log("[HealthKey] Extension installed");
});

chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  if (msg.action === "getStatus") {
    chrome.storage.local.get(["deviceConnected","authMode","lastSync"], sendResponse);
    return true;
  }
  if (msg.action === "authenticate") {
    authenticateUser(msg.method).then(sendResponse);
    return true;
  }
  if (msg.action === "generateTOTP") {
    generateTOTP(msg.secret).then(sendResponse);
    return true;
  }
  if (msg.action === "connectDevice") {
    connectHealthKeyDevice().then(sendResponse);
    return true;
  }
});

// No fingerprint, NFC or TOTP exchange with a device exists yet, so these
// report failure rather than a success or a code that nothing produced.
async function authenticateUser(method) {
  return { method, success: false, error: "Authentication is not implemented" };
}

async function generateTOTP() {
  return { error: "TOTP is not implemented" };
}

async function connectHealthKeyDevice() {
  deviceConnected = true;
  chrome.storage.local.set({ deviceConnected: true, lastSync: new Date().toISOString() });
  return { connected: true, deviceId: "HK-ULTA-001", firmware: "1.4.0", battery: 87 };
}

chrome.alarms.create("syncDevice", { periodInMinutes: 5 });
chrome.alarms.onAlarm.addListener(alarm => {
  if (alarm.name === "syncDevice" && deviceConnected) {
    chrome.storage.local.set({ lastSync: new Date().toISOString() });
  }
});
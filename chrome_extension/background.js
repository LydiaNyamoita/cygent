// background.js

// ---- Config ----
const API_BASE = "http://127.0.0.1:8000";
const CHECK_COOLDOWN_MS = 8000; // per-tab cooldown to avoid spamming backend
const NOTIF_ICON = "icon.png";

// Track last-checked URL per tab and last-notified URL to avoid dupes
const tabState = new Map(); // tabId -> { lastUrl, lastCheckedAt, lastNotifiedUrl }

// Utility: safe notify
function notify(title, message, idPrefix = "cyber-hygiene-") {
  const id = `${idPrefix}${Date.now()}`;
  chrome.notifications.create(
    id,
    {
      type: "basic",
      iconUrl: NOTIF_ICON,
      title: title || "Cyber Hygiene",
      message: message || "",
      priority: 2,
    },
    () => {
      if (chrome.runtime.lastError) {
        console.error("Notification error:", chrome.runtime.lastError.message);
      }
    }
  );
  return id;
}

// Optional: click to focus current tab
chrome.notifications.onClicked.addListener((_id) => {
  chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
    if (tabs?.[0]?.id) chrome.tabs.update(tabs[0].id, { active: true });
  });
});

// Message bus from content script (generic notifications)
chrome.runtime.onMessage.addListener((request) => {
  if (request?.type === "SHOW_NOTIFICATION") {
    notify(request.title, request.message, "cyber-hygiene-notif-");
  }
});

// ---- URL risk check (prefers POST /analyze_url; falls back to GET /phishing_check) ----
async function analyzeUrlRisk(url) {
  // Try POST /analyze_url
  try {
    const r = await fetch(`${API_BASE}/analyze_url`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url }),
    });
    if (r.ok) return await r.json();
    throw new Error(`POST /analyze_url -> HTTP ${r.status}`);
  } catch (e) {
    // Fallback to GET /phishing_check?text=
    try {
      const r2 = await fetch(`${API_BASE}/phishing_check?text=${encodeURIComponent(url)}`);
      if (r2.ok) return await r2.json();
      throw new Error(`GET /phishing_check -> HTTP ${r2.status}`);
    } catch (e2) {
      console.error("[Cyber Hygiene] analyzeUrlRisk failed:", e, "fallback:", e2);
      return null;
    }
  }
}

function shouldCheck(tabId, url) {
  const now = Date.now();
  const s = tabState.get(tabId) || {};
  if (s.lastUrl === url && now - (s.lastCheckedAt || 0) < CHECK_COOLDOWN_MS) return false;
  return true;
}

function recordChecked(tabId, url) {
  const s = tabState.get(tabId) || {};
  s.lastUrl = url;
  s.lastCheckedAt = Date.now();
  tabState.set(tabId, s);
}

function alreadyNotified(tabId, url) {
  const s = tabState.get(tabId) || {};
  return s.lastNotifiedUrl === url;
}

function recordNotified(tabId, url) {
  const s = tabState.get(tabId) || {};
  s.lastNotifiedUrl = url;
  tabState.set(tabId, s);
}

// Core: check a tab's URL and alert if risky
// async function checkTabUrl(tabId, url) {
//   if (!url || !/^https?:\/\//i.test(url)) return;
//   if (!shouldCheck(tabId, url)) return;

//   recordChecked(tabId, url);
//   const result = await analyzeUrlRisk(url);
//   if (!result) return;

//   const risk = String(result.risk || "").toLowerCase();
//   const msg =
//     result.message ||
//     (risk === "high"
//       ? "Suspicious page detected."
//       : risk === "medium"
//       ? "This page looks somewhat risky."
//       : "URL scanned.");

//   if (risk === "high") {
//     if (!alreadyNotified(tabId, url)) {
//       notify("⚠️ Cyber Hygiene Alert", msg, "cyber-hygiene-alert-");
//       recordNotified(tabId, url);
//     }
//   } else if (risk === "medium") {
//     // Optional: notify for medium too (comment out if not desired)
//     if (!alreadyNotified(tabId, url)) {
//       notify("⚠️ Caution Recommended", msg, "cyber-hygiene-warn-");
//       recordNotified(tabId, url);
//     }
//   } else {
//     // Low risk: no notification; could log silently if you want
//   }
// }


async function checkTabUrl(tabId, url) {
  if (!url || !/^https?:\/\//i.test(url)) return;
  if (!shouldCheck(tabId, url)) return;

  recordChecked(tabId, url);
  const result = await analyzeUrlRisk(url);
  if (!result) return;

  const risk = String(result.risk || "").toLowerCase();
  const msg = result.advice || result.message || "URL scanned.";

  console.log("[Cyber Hygiene] API result:", result);
  console.log("[Cyber Hygiene] Notification msg:", msg);

  if (!alreadyNotified(tabId, url)) {
  let title = "Cyber Hygiene Check"; // one consistent title
  let msg = result.advice || result.message || "URL scanned.";

  const notifId = notify(title, msg, "cyber-hygiene-");
  recordNotified(tabId, url);

  setTimeout(() => chrome.notifications.clear(notifId), 2000);
}
 

//   if (!alreadyNotified(tabId, url)) {
//   let title, iconPrefix;
//   if (risk === "high") {
//     title = "⚠️ Cyber Hygiene Alert";
//     iconPrefix = "cyber-hygiene-alert-";
//   } else if (risk === "medium") {
//     title = "⚠️ Caution Recommended";
//     iconPrefix = "cyber-hygiene-warn-";
//   } else {
//     title = "✅ Safe Site";
//     iconPrefix = "cyber-hygiene-safe-";
//   }

//   const notifId = notify(title, msg, iconPrefix);
//   recordNotified(tabId, url);

//   // Auto-clear after 2 seconds
//   setTimeout(() => chrome.notifications.clear(notifId), 2000);
// }
}


// Trigger on navigation complete (most reliable signal)
chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
  // When a tab finishes loading a https? page, check it
  if (changeInfo.status === "complete" && tab?.url) {
    checkTabUrl(tabId, tab.url);
    return;
  }

  // If URL is changing mid-load, you can check on URL change too
  if (changeInfo.url) {
    checkTabUrl(tabId, changeInfo.url);
  }
});

// Also check when user switches tabs (fresh page may already be loaded)
chrome.tabs.onActivated.addListener(async ({ tabId }) => {
  const tab = await chrome.tabs.get(tabId);
  if (tab?.url) checkTabUrl(tabId, tab.url);
});


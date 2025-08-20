// // (async () => {
// //   const API_BASE = "http://127.0.0.1:8000"; // FastAPI backend
// //   const pageUrl = location.href;

// //   // ---- utils ----
// //   const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
// //   const hash = async (str) => {
// //     const buffer = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(str));
// //     return Array.from(new Uint8Array(buffer)).map((b) => b.toString(16).padStart(2, "0")).join("");
// //   };
// //   const now = () => Date.now();

// //   // Debounce helper
// //   const debounce = (fn, wait = 800) => {
// //     let t;
// //     return (...args) => {
// //       clearTimeout(t);
// //       t = setTimeout(() => fn(...args), wait);
// //     };
// //   };

// //   // Basic notify wrapper
// //   const notify = (title, message) => {
// //     chrome.runtime.sendMessage({ type: "SHOW_NOTIFICATION", title, message });
// //   };

// //   // ---- URL banner UI ----
// //   const ensureBanner = () => {
// //     let el = document.getElementById("__cyber_hygiene_banner");
// //     if (!el) {
// //       el = document.createElement("div");
// //       el.id = "__cyber_hygiene_banner";
// //       el.style.position = "fixed";
// //       el.style.top = "10px";
// //       el.style.right = "10px";
// //       el.style.zIndex = "2147483647";
// //       el.style.padding = "10px 14px";
// //       el.style.borderRadius = "10px";
// //       el.style.boxShadow = "0 4px 14px rgba(0,0,0,.2)";
// //       el.style.fontFamily = "system-ui, -apple-system, Segoe UI, Roboto, Arial, sans-serif";
// //       el.style.fontSize = "14px";
// //       el.style.color = "#fff";
// //       el.style.cursor = "default";
// //       el.style.maxWidth = "360px";
// //       el.style.lineHeight = "1.4";
// //       document.documentElement.appendChild(el);
// //     }
// //     return el;
// //   };

// //   const setBanner = (status, text) => {
// //     const el = ensureBanner();
// //     if (status === "safe") {
// //       el.style.background = "#15803d"; // green-700
// //       el.textContent = `✅ Safe: ${text}`;
// //     } else if (status === "warn") {
// //       el.style.background = "#b45309"; // amber-700
// //       el.textContent = `⚠️ Caution: ${text}`;
// //     } else {
// //       el.style.background = "#b91c1c"; // red-700
// //       el.textContent = `🚫 Unsafe: ${text}`;
// //     }
// //   };

// //   // ---- 1) Analyze URL on tab load ----
// //   try {
// //     const res = await fetch(`${API_BASE}/analyze_url`, {
// //       method: "POST",
// //       headers: { "Content-Type": "application/json" },
// //       body: JSON.stringify({ url: pageUrl })
// //     });
// //     const data = await res.json();

// //     // Normalize response
// //     const risk = (data.risk || "").toLowerCase();   // "low" | "medium" | "high"
// //     const msg = data.message || (risk === "high" ? "Suspicious page detected." : "URL scanned.");

// //     if (risk === "high") {
// //       setBanner("danger", msg);
// //       notify("⚠️ Cyber Hygiene Alert", msg);
// //     } else if (risk === "medium") {
// //       setBanner("warn", msg);
// //     } else {
// //       setBanner("safe", msg || "This link appears safe.");
// //     }
// //   } catch (err) {
// //     console.error("[Cyber Hygiene] URL analysis error:", err);
// //   }

// //   // ---- 2) Password Hygiene (debounced + rate-limited) ----
// //   // Rate limit: 1 password notification per 15s per tab
// //   let lastPwNotifyAt = 0;
// //   const PW_NOTIFY_COOLDOWN_MS = 15000;

// //   const evaluatePassword = async (password) => {
// //     if (!password || password.length < 6) return; // too short to analyze

// //     const hashed = await hash(password);
// //     const saved = await chrome.storage.local.get(["passwordHashes", "pepper"]);
// //     const hashes = saved.passwordHashes || [];

// //     // (optional) Pepper to reduce correlation across machines
// //     let pepper = saved.pepper;
// //     if (!pepper) {
// //       pepper = crypto.getRandomValues(new Uint8Array(16)).join("");
// //       await chrome.storage.local.set({ pepper });
// //     }
// //     const deviceScopedHash = await hash(hashed + pepper);

// //     let message = null;

// //     // Weakness checks
// //     const onlyLetters = /^[A-Za-z]+$/.test(password);
// //     const onlyDigits = /^\d+$/.test(password);
// //     const tooShort = password.length < 8;
// //     const missingVariety = !/[A-Z]/.test(password) || !/[a-z]/.test(password) || !/\d/.test(password) || !/[^\w]/.test(password);

// //     if (tooShort || onlyLetters || onlyDigits || missingVariety) {
// //       message = "Weak Password: use ≥ 8 chars with upper/lower, number, and a symbol.";
// //     }

// //     // Reuse detection (device-scoped)
// //     if (hashes.includes(deviceScopedHash)) {
// //       message = "Reused Password: choose a unique password for each site.";
// //     } else {
// //       hashes.push(deviceScopedHash);
// //       await chrome.storage.local.set({ passwordHashes: hashes });
// //     }

// //     // Notify if needed and not too frequent
// //     if (message && now() - lastPwNotifyAt > PW_NOTIFY_COOLDOWN_MS) {
// //       lastPwNotifyAt = now();
// //       notify("🛡️ Password Hygiene", message);
// //     }
// //   };

// //   const onPasswordInput = debounce((e) => {
// //     if (e?.target?.type === "password") {
// //       evaluatePassword(e.target.value);
// //     }
// //   }, 800); // 800ms after user stops typing

// //   document.addEventListener("input", onPasswordInput, true);

// //   // ---- 3) Fingerprinting detection ----
// //   const detectFingerprinting = () => {
// //     const notifyFingerprint = () => {
// //       notify("🔍 Fingerprinting Detected", "This site may be fingerprinting your browser. Be cautious.");
// //     };

// //     // Canvas
// //     const originalToDataURL = HTMLCanvasElement.prototype.toDataURL;
// //     HTMLCanvasElement.prototype.toDataURL = function (...args) {
// //       notifyFingerprint();
// //       return originalToDataURL.apply(this, args);
// //     };

// //     const originalGetImageData = CanvasRenderingContext2D.prototype.getImageData;
// //     CanvasRenderingContext2D.prototype.getImageData = function (...args) {
// //       notifyFingerprint();
// //       return originalGetImageData.apply(this, args);
// //     };

// //     // Audio
// //     if (window.AudioContext) {
// //       const originalCreateAnalyser = window.AudioContext.prototype.createAnalyser;
// //       window.AudioContext.prototype.createAnalyser = function () {
// //         notifyFingerprint();
// //         return originalCreateAnalyser.apply(this, arguments);
// //       };
// //     }
// //   };
// //   detectFingerprinting();
// // })();


// // chrome_extension/content.js
// // chrome_extension/content.js




// (async () => {
//   const API_BASE = "http://127.0.0.1:8000";
//   const PAGE_URL = location.href;

//   // --- helpers ---
//   const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
//   const now = () => Date.now();

//   const sha256Hex = async (str) => {
//     const buf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(str));
//     return Array.from(new Uint8Array(buf)).map(b => b.toString(16).padStart(2, "0")).join("");
//   };

//   const notify = (title, message) => {
//     chrome.runtime.sendMessage({ type: "SHOW_NOTIFICATION", title, message });
//   };

//   const debounce = (fn, wait = 800) => {
//     let t;
//     return (...args) => {
//       clearTimeout(t);
//       t = setTimeout(() => fn(...args), wait);
//     };
//   };

//   // --- user_id + pepper (scoped hash) ---
//   const store = await chrome.storage.local.get(["user_id", "pepper"]);
//   let USER_ID = store.user_id;
//   if (!USER_ID) {
//     USER_ID = "user_" + Math.random().toString(16).slice(2, 10);
//     await chrome.storage.local.set({ user_id: USER_ID });
//   }
//   let PEPPER = store.pepper;
//   if (!PEPPER) {
//     PEPPER = Array.from(crypto.getRandomValues(new Uint8Array(16)))
//       .map(x => x.toString(16).padStart(2, "0"))
//       .join("");
//     await chrome.storage.local.set({ pepper: PEPPER });
//   }

//   // --- strength checks (client-side)
//   const COMMON = new Set([
//     "password","123456","123456789","qwerty","abc123","111111","12345678",
//     "iloveyou","admin","welcome","monkey","dragon","football","letmein",
//     "login","princess","qwerty123","1234567","sunshine","1q2w3e4r","000000"
//   ]);
//   const KEY_ROWS = ["1234567890","qwertyuiop","asdfghjkl","zxcvbnm"];

//   function hasKeyboardRun(s, n=4){
//     const low = s.toLowerCase();
//     for (const row of KEY_ROWS) {
//       for (let i=0;i<=row.length-n;i++){
//         const f = row.slice(i,i+n);
//         const r = [...f].reverse().join("");
//         if (low.includes(f) || low.includes(r)) return true;
//       }
//     }
//     return false;
//   }
//   function hasDigitSeq(s, n=4){
//     const digits = (s.match(/\d/g) || []).join("");
//     if (digits.length < n) return false;
//     const asc = "0123456789", desc = "9876543210";
//     for (let i=0;i<=digits.length-n;i++){
//       const chunk = digits.slice(i,i+n);
//       if (asc.includes(chunk) || desc.includes(chunk)) return true;
//     }
//     return false;
//   }
//   function entropyBits(s){
//     let charset = 0;
//     if (/[a-z]/.test(s)) charset += 26;
//     if (/[A-Z]/.test(s)) charset += 26;
//     if (/\d/.test(s))   charset += 10;
//     if (/[^\w]/.test(s)) charset += 33;
//     if (!charset) charset = 1;
//     return s.length * Math.log2(charset);
//   }
//   function evaluateStrength(password){
//     const issues = [];
//     const suggestions = [];
//     const len = password.length;
//     const hasLower = /[a-z]/.test(password);
//     const hasUpper = /[A-Z]/.test(password);
//     const hasDigit = /\d/.test(password);
//     const hasSymbol = /[^\w]/.test(password);
//     const classes = [hasLower,hasUpper,hasDigit,hasSymbol].filter(Boolean).length;

//     if (len < 8){ issues.push("Too short (< 8)."); suggestions.push("Use at least 12+ characters."); }
//     if (classes < 3){ issues.push("Missing character variety."); suggestions.push("Include upper/lower, digits, symbol."); }
//     if (COMMON.has(password.toLowerCase())){ issues.push("Common password."); suggestions.push("Avoid common passwords; use passphrases."); }
//     if (/^[A-Za-z]+$/.test(password)){ issues.push("Only letters."); suggestions.push("Add digits and symbols."); }
//     if (/^\d+$/.test(password)){ issues.push("Only digits."); suggestions.push("Add letters and symbols."); }
//     if (hasDigitSeq(password, 4)){ issues.push("Sequential numbers detected."); suggestions.push("Avoid 1234/4321."); }
//     if (hasKeyboardRun(password, 4)){ issues.push("Keyboard pattern detected."); suggestions.push("Avoid qwerty/asdf."); }

//     const ent = entropyBits(password);
//     let score = 0;
//     if (len >= 8 && classes >= 2) score = 1;
//     if (len >= 10 && classes >= 3 && ent >= 40) score = 2;
//     if (len >= 12 && classes >= 3 && ent >= 55 && issues.length === 0) score = 3;
//     if (len >= 14 && classes === 4 && ent >= 65 && issues.length === 0) score = 4;
//     if (issues.includes("Common password.")) score = Math.min(score, 1);

//     return {
//       score,
//       issues,
//       suggestions: [...new Set(suggestions)],
//       length: len,
//       classes,
//       entropy_bits: Math.round(ent*10)/10
//     };
//   }

//   // --- local reuse cache (device-scoped) to avoid spamming user
//   const saved = await chrome.storage.local.get(["passwordHashes"]);
//   const localHashes = saved.passwordHashes || [];

//   // rate limit notifications per tab
//   let lastPwNotifyAt = 0;
//   const PW_NOTIFY_COOLDOWN_MS = 15000;

//   const sendPasswordEvent = debounce(async (password) => {
//     try {
//       if (!password || password.length < 6) return;

//       const strength = evaluateStrength(password);
//       // device/user-scoped hash (privacy-preserving)
//       const scopedHash = await sha256Hex(`${password}:${PEPPER}:${USER_ID}`);

//       // local reuse check (device-only)
//       let localMessage = null;
//       if (localHashes.includes(scopedHash)) {
//         localMessage = "Reused Password: choose a unique password for each site.";
//       } else {
//         localHashes.push(scopedHash);
//         await chrome.storage.local.set({ passwordHashes: localHashes });
//       }
//       if (strength.score <= 1 && !localMessage) {
//         localMessage = "Weak Password: use ≥ 12 chars with upper/lower, number, and a symbol.";
//       }

//       // notify user (rate-limited)
//       if (localMessage && (now() - lastPwNotifyAt > PW_NOTIFY_COOLDOWN_MS)) {
//         lastPwNotifyAt = now();
//         notify("🛡️ Password Hygiene", localMessage);
//       }

//       // send to backend for logging + server-side reuse tracking
//       await fetch(`${API_BASE}/check_password`, {
//         method: "POST",
//         headers: { "Content-Type": "application/json" },
//         body: JSON.stringify({
//           user_id: USER_ID,
//           password_hash: scopedHash,
//           strength,
//           source: "content",
//           page_url: PAGE_URL
//         })
//       }).catch(() => {});
//     } catch (e) {
//       // silent fail to avoid breaking the page
//       console.warn("[Cyber Hygiene] password send failed:", e);
//     }
//   }, 900);

//   // listen to password fields (capture to catch React/etc.)
//   document.addEventListener("input", (e) => {
//     try {
//       const t = e.target;
//       if (!t) return;
//       // standard inputs
//       if (t.tagName === "INPUT" && t.type === "password") {
//         sendPasswordEvent(t.value || "");
//         return;
//       }
//       // fallback: attribute changes from frameworks
//       if (t.getAttribute && (t.getAttribute("type") === "password")) {
//         sendPasswordEvent(t.value || "");
//       }
//     } catch {}
//   }, true);

//   // --- (keep your existing URL/GSB banner & fingerprinting code if you had it) ---
// })();


// chrome_extension/content.js
(async () => {
  const API_BASE = "http://127.0.0.1:8000";
  const PAGE_URL = location.href;

  const sha256Hex = async (str) => {
    const buf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(str));
    return Array.from(new Uint8Array(buf)).map(b => b.toString(16).padStart(2, "0")).join("");
  };
  const notify = (title, message) => chrome.runtime.sendMessage({ type: "SHOW_NOTIFICATION", title, message });
  const debounce = (fn, wait = 900) => { let t; return (...a)=>{ clearTimeout(t); t=setTimeout(()=>fn(...a), wait); }; };
  const now = () => Date.now();

  // user_id + pepper
  const store = await chrome.storage.local.get(["user_id", "pepper", "passwordHashes"]);
  let USER_ID = store.user_id || ("user_" + Math.random().toString(16).slice(2, 10));
  let PEPPER = store.pepper;
  if (!PEPPER) {
    PEPPER = Array.from(crypto.getRandomValues(new Uint8Array(16))).map(x=>x.toString(16).padStart(2,"0")).join("");
  }
  await chrome.storage.local.set({ user_id: USER_ID, pepper: PEPPER });

  const COMMON = new Set(["password","123456","123456789","qwerty","abc123","111111","12345678","iloveyou","admin","welcome","monkey","dragon","football","letmein","login","princess","qwerty123","1234567","sunshine","1q2w3e4r","000000"]);
  const KEY_ROWS = ["1234567890","qwertyuiop","asdfghjkl","zxcvbnm"];
  const hasKeyboardRun = (s,n=4)=>{const low=s.toLowerCase();for(const row of KEY_ROWS){for(let i=0;i<=row.length-n;i++){const f=row.slice(i,i+n);const r=[...f].reverse().join("");if(low.includes(f)||low.includes(r))return true;}}return false;};
  const hasDigitSeq = (s,n=4)=>{const digits=(s.match(/\d/g)||[]).join("");if(digits.length<n)return false;const asc="0123456789",desc="9876543210";for(let i=0;i<=digits.length-n;i++){const c=digits.slice(i,i+n);if(asc.includes(c)||desc.includes(c))return true;}return false;};
  const entropyBits = (s)=>{let charset=0;if(/[a-z]/.test(s))charset+=26;if(/[A-Z]/.test(s))charset+=26;if(/\d/.test(s))charset+=10;if(/[^\w]/.test(s))charset+=33;if(!charset)charset=1;return s.length*Math.log2(charset);};
  function evaluateStrength(pw){
    const issues=[], sug=[];
    const len=pw.length, hasL=/[a-z]/.test(pw), hasU=/[A-Z]/.test(pw), hasD=/\d/.test(pw), hasS=/[^\w]/.test(pw);
    const classes=[hasL,hasU,hasD,hasS].filter(Boolean).length;
    if(len<8){issues.push("Too short (< 8).");sug.push("Use at least 12+ characters.");}
    if(classes<3){issues.push("Missing character variety.");sug.push("Include upper/lower, digits, symbol.");}
    if(COMMON.has(pw.toLowerCase())){issues.push("Common password.");sug.push("Avoid common passwords; use passphrases.");}
    if(/^[A-Za-z]+$/.test(pw)){issues.push("Only letters.");sug.push("Add digits and symbols.");}
    if(/^\d+$/.test(pw)){issues.push("Only digits.");sug.push("Add letters and symbols.");}
    if(hasDigitSeq(pw,4)){issues.push("Sequential numbers detected.");sug.push("Avoid 1234/4321.");}
    if(hasKeyboardRun(pw,4)){issues.push("Keyboard pattern detected.");sug.push("Avoid qwerty/asdf.");}
    const ent=entropyBits(pw);
    let score=0;
    if(len>=8&&classes>=2)score=1;
    if(len>=10&&classes>=3&&ent>=40)score=2;
    if(len>=12&&classes>=3&&issues.length===0&&ent>=55)score=3;
    if(len>=14&&classes===4&&issues.length===0&&ent>=65)score=4;
    if(issues.includes("Common password."))score=Math.min(score,1);
    return {score, issues, suggestions:[...new Set(sug)], length:len, classes, entropy_bits:Math.round(ent*10)/10};
  }

  let localHashes = store.passwordHashes || [];
  let lastPwNotifyAt = 0;
  const COOLDOWN = 15000;

  const sendPasswordEvent = debounce(async (password) => {
    if (!password || password.length < 6) return;

    const strength = evaluateStrength(password);
    const scopedHash = await sha256Hex(`${password}:${PEPPER}:${USER_ID}`);

    let localMsg = null;
    if (localHashes.includes(scopedHash)) {
      localMsg = "Reused Password: choose a unique password for each site.";
    } else {
      localHashes.push(scopedHash);
      await chrome.storage.local.set({ passwordHashes: localHashes });
    }
    if (strength.score <= 1 && !localMsg) {
      localMsg = "Weak Password: use ≥ 12 chars with upper/lower, number, and a symbol.";
    }

    if (localMsg && (Date.now() - lastPwNotifyAt > COOLDOWN)) {
      lastPwNotifyAt = Date.now();
      notify("🛡️ Password Hygiene", localMsg);
    }

    // DEBUG: log to console so you can see it in DevTools (on the page)
    console.log("[Cyber Hygiene] posting /check_password", { user: USER_ID, page: PAGE_URL, score: strength.score });

    try {
      const r = await fetch(`${API_BASE}/check_password`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          user_id: USER_ID,
          password_hash: scopedHash,
          strength,
          source: "content",
          page_url: PAGE_URL
        })
      });
      if (!r.ok) {
        console.warn("[Cyber Hygiene] /check_password HTTP", r.status);
      }
    } catch (e) {
      console.warn("[Cyber Hygiene] /check_password failed:", e);
    }
  }, 900);

  // Listen to password inputs (capture phase to catch frameworks)
  document.addEventListener("input", (e) => {
    const t = e.target;
    if (!t) return;
    if (t.tagName === "INPUT" && (t.type === "password" || t.getAttribute("type") === "password")) {
      sendPasswordEvent(t.value || "");
    }
  }, true);
})();

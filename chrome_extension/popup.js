// // popup.js
// document.getElementById("nudgeButton").addEventListener("click", async () => {
//   const behavior = document.getElementById("behaviorSelect").value;
//   const res = await fetch(`http://127.0.0.1:8000/nudge?user_id=user_001&behavior=${behavior}`);
//   const data = await res.json();
//   document.getElementById("nudgeOutput").innerText = data.nudge;
// });

// document.getElementById("phishButton").addEventListener("click", async () => {
//   const inputText = document.getElementById("phishInput").value.trim();
//   if (!inputText) {
//     document.getElementById("phishResult").innerText = "Please enter text or URL to analyze.";
//     return;
//   }

//   const res = await fetch("http://127.0.0.1:8000/analyze_url", {
//     method: "POST",
//     headers: {
//       "Content-Type": "application/json"
//     },
//     body: JSON.stringify({ url: inputText })
//   });

//   const data = await res.json();
//   const resultEl = document.getElementById("phishResult");
//   resultEl.innerText = `Verdict: ${data.risk.toUpperCase()} - ${data.message}`;
//   resultEl.className = data.risk === "none" ? "safe" : "phishing";
// });


// chrome_extension/popup.js
(async () => {
  const API_BASE = "http://127.0.0.1:8000";

  // --- Grab elements that may or may not exist ---
  const els = {
    behaviorSelect: document.getElementById("behaviorSelect"),
    nudgeButton: document.getElementById("nudgeButton"),
    nudgeOutput: document.getElementById("nudgeOutput"),
    phishInput: document.getElementById("phishInput"),
    phishButton: document.getElementById("phishButton"),
    phishResult: document.getElementById("phishResult"),
    // Optional password test UI (only used if present in popup.html)
    testPw: document.getElementById("testPw"),
    testBtn: document.getElementById("testBtn"),
    testOut: document.getElementById("testOut"),
    userIdLabel: document.getElementById("userId"), // optional label to show user id
  };

  // --- Load or create user_id + pepper (kept in chrome.storage) ---
  const store = await chrome.storage.local.get(["user_id", "pepper"]);
  let USER_ID = store.user_id;
  if (!USER_ID) {
    USER_ID = "user_" + Math.random().toString(16).slice(2, 10);
    await chrome.storage.local.set({ user_id: USER_ID });
  }
  let PEPPER = store.pepper;
  if (!PEPPER) {
    PEPPER = Array.from(crypto.getRandomValues(new Uint8Array(16)))
      .map(x => x.toString(16).padStart(2, "0"))
      .join("");
    await chrome.storage.local.set({ pepper: PEPPER });
  }
  if (els.userIdLabel) els.userIdLabel.textContent = USER_ID;

  // --- Crypto + strength helpers ---
  const sha256Hex = async (str) => {
    const buf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(str));
    return Array.from(new Uint8Array(buf)).map(b => b.toString(16).padStart(2, "0")).join("");
  };

  const COMMON = new Set([
    "password","123456","123456789","qwerty","abc123","111111","12345678",
    "iloveyou","admin","welcome","monkey","dragon","football","letmein",
    "login","princess","qwerty123","1234567","sunshine","1q2w3e4r","000000"
  ]);
  const KEY_ROWS = ["1234567890","qwertyuiop","asdfghjkl","zxcvbnm"];

  function hasKeyboardRun(s, n=4){
    const low = s.toLowerCase();
    for (const row of KEY_ROWS) {
      for (let i=0;i<=row.length-n;i++){
        const f = row.slice(i,i+n);
        const r = [...f].reverse().join("");
        if (low.includes(f) || low.includes(r)) return true;
      }
    }
    return false;
  }
  function hasDigitSeq(s, n=4){
    const digits = (s.match(/\d/g) || []).join("");
    if (digits.length < n) return false;
    const asc = "0123456789", desc = "9876543210";
    for (let i=0;i<=digits.length-n;i++){
      const chunk = digits.slice(i,i+n);
      if (asc.includes(chunk) || desc.includes(chunk)) return true;
    }
    return false;
  }
  function entropyBits(s){
    let charset = 0;
    if (/[a-z]/.test(s)) charset += 26;
    if (/[A-Z]/.test(s)) charset += 26;
    if (/\d/.test(s))   charset += 10;
    if (/[^\w]/.test(s)) charset += 33;
    if (!charset) charset = 1;
    return s.length * Math.log2(charset);
  }
  function evaluateStrength(password){
    const issues = [];
    const suggestions = [];
    const len = password.length;
    const hasLower = /[a-z]/.test(password);
    const hasUpper = /[A-Z]/.test(password);
    const hasDigit = /\d/.test(password);
    const hasSymbol = /[^\w]/.test(password);
    const classes = [hasLower,hasUpper,hasDigit,hasSymbol].filter(Boolean).length;

    if (len < 8){ issues.push("Too short (< 8)."); suggestions.push("Use at least 12+ characters."); }
    if (classes < 3){ issues.push("Missing character variety."); suggestions.push("Include upper/lower, digits, symbol."); }
    if (COMMON.has(password.toLowerCase())){ issues.push("Common password."); suggestions.push("Avoid common passwords; use passphrases."); }
    if (/^[A-Za-z]+$/.test(password)){ issues.push("Only letters."); suggestions.push("Add digits and symbols."); }
    if (/^\d+$/.test(password)){ issues.push("Only digits."); suggestions.push("Add letters and symbols."); }
    if (hasDigitSeq(password, 4)){ issues.push("Sequential numbers detected."); suggestions.push("Avoid 1234/4321."); }
    if (hasKeyboardRun(password, 4)){ issues.push("Keyboard pattern detected."); suggestions.push("Avoid qwerty/asdf."); }

    const ent = entropyBits(password);
    let score = 0;
    if (len >= 8 && classes >= 2) score = 1;
    if (len >= 10 && classes >= 3 && ent >= 40) score = 2;
    if (len >= 12 && classes >= 3 && ent >= 55 && issues.length === 0) score = 3;
    if (len >= 14 && classes === 4 && ent >= 65 && issues.length === 0) score = 4;
    if (issues.includes("Common password.")) score = Math.min(score, 1);

    return {
      score,
      issues,
      suggestions: [...new Set(suggestions)],
      length: len,
      classes,
      entropy_bits: Math.round(ent*10)/10
    };
  }

  // -----------------------------
  // 1) NUDGE (unchanged)
  // -----------------------------
  if (els.nudgeButton && els.behaviorSelect && els.nudgeOutput) {
    els.nudgeButton.addEventListener("click", async () => {
      const behavior = els.behaviorSelect.value;
      const res = await fetch(`${API_BASE}/nudge?user_id=${encodeURIComponent(USER_ID)}&behavior=${encodeURIComponent(behavior)}`);
      const data = await res.json();
      els.nudgeOutput.innerText = data.nudge || "No nudge returned.";
    });
  }

  // -----------------------------
  // 2) PHISHING ANALYZE (unchanged)
  // -----------------------------
  if (els.phishButton && els.phishInput && els.phishResult) {
    els.phishButton.addEventListener("click", async () => {
      const inputText = els.phishInput.value.trim();
      if (!inputText) {
        els.phishResult.innerText = "Please enter text or URL to analyze.";
        return;
      }
      const res = await fetch(`${API_BASE}/analyze_url`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url: inputText, user_id: USER_ID })
      });
      const data = await res.json();
      els.phishResult.innerText = `Verdict: ${(data.risk || "none").toUpperCase()} - ${data.message || ""}`;
      els.phishResult.className = (String(data.risk || "").toLowerCase() === "none") ? "safe" : "phishing";
    });
  }

  // -----------------------------
  // 3) PASSWORD CHECK (hash-only) — optional UI
  //    Works if your popup.html includes:
  //    <input id="testPw" type="password"> <button id="testBtn">Check</button> <p id="testOut"></p>
  // -----------------------------
  if (els.testBtn && els.testPw && els.testOut) {
    els.testBtn.addEventListener("click", async () => {
      const pw = (els.testPw.value || "").trim();
      if (!pw) {
        els.testOut.textContent = "Enter a password to test.";
        return;
      }

      const strength = evaluateStrength(pw);
      // device/user-scoped hash
      const scopedHash = await sha256Hex(`${pw}:${PEPPER}:${USER_ID}`);

      try {
        const r = await fetch(`${API_BASE}/check_password`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            user_id: USER_ID,
            password_hash: scopedHash,
            strength,
            source: "popup"
          })
        });
        const data = await r.json();
        els.testOut.textContent = `${(data.verdict || "").toUpperCase()}: ${data.message || ""}`;
      } catch (e) {
        els.testOut.textContent = "Password check failed. Is the API running?";
      }
    });
  }
})();

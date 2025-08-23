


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
      console.log("[DEBUG] sendPasswordEvent triggered with:", password);

    if (!password || password.length < 6) return;

    const strength = evaluateStrength(password);
    const scopedHash = await sha256Hex(`${password}:${PEPPER}:${USER_ID}`);

  //   let localMsg = null;
  //   if (localHashes.includes(scopedHash)) {
  //     localMsg = "Reused Password: choose a unique password for each site.";
  //   } else {
  //     localHashes.push(scopedHash);
  //     await chrome.storage.local.set({ passwordHashes: localHashes });
  //   }
  //   if (strength.score <= 1 && !localMsg) {
  //     localMsg = "Weak Password: use ≥ 12 chars with upper/lower, number, and a symbol.";
  //   }

  //   // if (localMsg && (Date.now() - lastPwNotifyAt > COOLDOWN)) {
  //   //   lastPwNotifyAt = Date.now();
  //   //   notify("🛡️ Password Hygiene", localMsg);
  //   // }
  //   let notifyMsg = localMsg;

  // // Positive feedback if password is strong
  //   if (!localMsg && strength.score >= 3) {
  //     notifyMsg = "✅ Strong Password: good length and variety.";
  //   }

  //   // Only notify if message changed OR cooldown expired
  //   if (notifyMsg) {
  //     if (notifyMsg !== window.lastPwNotifyMsg || (Date.now() - lastPwNotifyAt > COOLDOWN)) {
  //       window.lastPwNotifyMsg = notifyMsg;
  //       lastPwNotifyAt = Date.now();
  //       notify("🛡️ Password Hygiene", notifyMsg);
  //     }
  //   }


    let localMsg = null;
if (localHashes.includes(scopedHash)) {
  localMsg = "Reused Password: choose a unique password for each site.";
} else {
  localHashes.push(scopedHash);
  await chrome.storage.local.set({ passwordHashes: localHashes });
}

if (strength.score <= 1 && !localMsg) {
  localMsg = "Weak Password: use ≥ 12 chars with upper/lower, number, and a symbol.";
} else if (strength.score >= 3 && !localMsg) {
  localMsg = "✅ Strong Password: good choice! Keep using unique, complex passwords.";
}

// send notification (with cooldown)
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

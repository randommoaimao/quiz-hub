// Quiz Hub sync: copies this site's saved progress (localStorage) to Firestore and back.
import { initializeApp } from "https://www.gstatic.com/firebasejs/13.5.1/firebase-app.js";
import { getAuth, GoogleAuthProvider, signInWithPopup, signInWithRedirect, getRedirectResult, onAuthStateChanged } from "https://www.gstatic.com/firebasejs/13.5.1/firebase-auth.js";
import { getFirestore, doc, getDoc, setDoc, serverTimestamp } from "https://www.gstatic.com/firebasejs/13.5.1/firebase-firestore.js";

// On the live address, sign-in runs through this site (see vercel.json) as a full-page redirect.
// Popups fail in the iPad Home Screen app. Other addresses (previews) keep the popup.
const ownDomain = location.hostname === "quiz-hub-orpin.vercel.app";

// Your Firebase web config
const firebaseConfig = {
  apiKey: "AIzaSyAHCDaXvmDrz2SIOHKEeq77UjBNo3w83L8",
  authDomain: ownDomain ? location.hostname : "quiz-hub-4c34f.firebaseapp.com",
  projectId: "quiz-hub-4c34f",
  appId: "1:82885874433:web:7e4dd3ab337c2b66bd0100"
};

const app = initializeApp(firebaseConfig);
const auth = getAuth(app);
const db = getFirestore(app);
if (ownDomain) getRedirectResult(auth).catch(e => alert("Sign in to sync failed: " + e.message));

const bar = document.createElement("div");
bar.className = "btnrow";
bar.style.marginTop = "12px";
// Lives in the Settings panel on the library home. The page redraws that panel, so it re-attaches the bar.
window.syncBar = bar;
document.getElementById("syncslot")?.appendChild(bar);

function button(label, onClick) {
  const b = document.createElement("button");
  b.textContent = label;
  b.type = "button";
  b.className = "btn soft";
  b.onclick = () => onClick().catch(e => alert(label + " failed: " + e.message));
  bar.appendChild(b);
}

const ref = () => doc(db, "users", auth.currentUser.uid, "data", "progress");

// Only the quiz hub's own keys (same filter as its Export backup)
const ownKeys = () => Object.keys(localStorage).filter(k => /^(quizskill-|hub-)/.test(k));

async function upload() {
  const items = {};
  ownKeys().forEach(k => { items[k] = localStorage.getItem(k); });
  const count = Object.keys(items).length;
  if (!count) return alert("No saved progress on this device, so nothing was uploaded.");
  if (!confirm(`Replace the cloud copy with this device's ${count} saved items?`)) return;
  await setDoc(ref(), { json: JSON.stringify(items), updatedAt: serverTimestamp() });
  alert("Uploaded.");
}

async function download() {
  const snap = await getDoc(ref());
  if (!snap.exists()) return alert("Nothing in the cloud yet. Upload from your other device first.");
  const when = snap.data().updatedAt.toDate().toLocaleString();
  if (!confirm(`Overwrite this device's progress with the copy from ${when}?`)) return;
  Object.entries(JSON.parse(snap.data().json)).filter(([k]) => /^(quizskill-|hub-)/.test(k)).forEach(([k, v]) => localStorage.setItem(k, v));
  location.reload();
}

onAuthStateChanged(auth, user => {
  bar.replaceChildren();
  if (user) {
    button("Upload", upload);
    button("Download", download);
  } else {
    button("Sign in to sync", () => (ownDomain ? signInWithRedirect : signInWithPopup)(auth, new GoogleAuthProvider()));
  }
});

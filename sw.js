const V = "quiz-hub-ed7b7e0376";
const URLS = ["/", "/drill.html", "/manifest.webmanifest", "/icon-512.png", "/apple-touch-icon.png", "/quizzes/Y1S1/CB1131/10/W10_20Q.html", "/quizzes/Y1S1/CB1131/10/W10_20Q_SetB.html", "/quizzes/Y1S1/CB1131/10/W10_20Q_v3.html", "/quizzes/Y1S1/CB1131/11/W11_20Q.html", "/quizzes/Y1S1/CB1131/5/W05_20Q_SetA.html", "/quizzes/Y1S1/CB1131/5/W05_20Q_SetB.html", "/quizzes/Y1S1/CB1131/5/W05_20Q_SetC.html", "/quizzes/Y1S1/CB1131/5/W05_20Q_SetD.html", "/quizzes/Y1S1/CB1131/6/W06_20Q.html", "/quizzes/Y1S1/CB1131/6/W06_20Q_SetB.html", "/quizzes/Y1S1/CB1131/6/W06_20Q_SetC.html", "/quizzes/Y1S1/CB1131/6/W06_20Q_v2.html", "/quizzes/Y1S1/CB1131/6/W06_20Q_v3.html", "/quizzes/Y1S1/CB1131/6-8/W06-08_Tutorial.html", "/quizzes/Y1S1/CB1131/9/W09_20Q.html", "/quizzes/Y1S1/CB1131/9/W09_20Q_SetB.html", "/quizzes/Y1S1/CB1131/9/W09_20Q_SetC.html", "/quizzes/Y1S1/CB1131/9/W09_20Q_v2.html", "/quizzes/Y1S1/CB1131/9/W09_20Q_v3.html", "/quizzes/Y1S1/CB1131/final/CB1131_Final_AllChapters.html", "/quizzes/Y1S1/CB1131/final/CB1131_Final_NewQs.html", "/quizzes/Y1S1/CB1131/final/CB1131_Final_Set2.html", "/quizzes/Y1S1/CB1131/final/CB1131_Final_Set3.html", "/quizzes/Y1S1/CB1131/final/CB1131_Final_Set4.html", "/quizzes/Y1S1/CB1131/final/CB1131_Final_Tutorials2-4.html", "/quizzes/Y1S1/CB1131/final/CB1131_Final_Tutorials2-4_Written.html", "/quizzes/Y1S1/CB1131/final/CB1131_Final_Tutorials5-8.html", "/quizzes/Y1S1/CB1131/final/CB1131_Final_Tutorials5-8_Written.html", "/quizzes/Y1S1/CB1131/final/CB1131_Final_Weak5-8.html", "/quizzes/Y1S1/CB1131/final/CB1131_Final_WeakTopics.html", "/quizzes/Y1S1/CB1131/final/CB1131_Final_Weak_Round3.html", "/quizzes/Y1S1/CB1131/mixed/Mixed_W5-6-9-10_Mix.html", "/quizzes/Y1S1/CB1131/mixed/Mixed_W5-6-9-10_Mix2.html", "/quizzes/Y1S1/CB1131/mixed/Mixed_W5-6-9-10_Weak.html", "/quizzes/Y1S1/EE5081/EE5081_Quiz1_Sample1.html", "/quizzes/Y1S1/EE5081/EE5081_Quiz2_Sample2.html", "/quizzes/Y1S1/EE5081/EE5081_Quiz3_Sample3.html", "/quizzes/Y1S1/EE5081/EE5081_Quiz4_Sample4.html", "/quizzes/Y1S1/EE5081/EE5081_Quiz5_Sample5.html", "/quizzes/Y1S1/EE5081/EE5081_Quiz6_Sample6.html", "/quizzes/Y1S1/EE5081/EE5081_Quiz7_Sample7.html", "/quizzes/Y1S1/EE5081/EE5081_Quiz8_Sample8.html", "/quizzes/Y1S1/EE5081/EE5081_Quiz9_Sample9.html", "/drill/CB1131.json", "/drill/EE5081.json"];
self.addEventListener("install", e => {
  e.waitUntil(caches.open(V).then(c => Promise.all(URLS.map(u => c.add(u).catch(() => {})))).then(() => self.skipWaiting()));
});
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== V).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener("fetch", e => {
  const r = e.request;
  if (r.method !== "GET") return;
  e.respondWith(
    fetch(r).then(res => {
      if (res.ok || res.type === "opaque") { const cp = res.clone(); caches.open(V).then(c => c.put(r, cp)); }
      return res;
    }).catch(() => caches.match(r, { ignoreSearch: true }).then(m => m || caches.match("/")))
  );
});

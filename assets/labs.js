/* Page exercises for sessions 2 to 6. Each LAB has groups of buttons and a pure run(choice), so node can test it. All of it is constructed. */
(function (root) {
  var line = function (kind, tag, text) { return [kind, tag, text]; };
  var LABS = {
    "logs-lab": {
      groups: [["q", "You ask", [["role", "Who borrowed the role?"], ["file", "Which letters were opened?"], ["net", "Where did the server send data?"]]], ["on", "Switched on before", [["none", "Nothing"], ["trail", "A trail"], ["file", "A trail with file events"], ["net", "Flow logs"]]], ["when", "You look after", [["day", "One day"], ["long", "Four months"]]]],
      start: { q: "file", on: "none", when: "day" },
      run: function (c) {
        var trail = c.on === "trail" || c.on === "file", long = c.when === "long";
        var ok = c.q === "role" ? trail || !long : c.q === "file" ? c.on === "file" : c.on === "net";
        var say = c.q === "role" ? (trail ? "The trail keeps the calls in your bucket for as long as you want." : long ? "AWS keeps its free history for 90 days. After four months, the lines are gone." : "This one is free. AWS keeps calls like AssumeRole for 90 days, also if you did nothing.")
          : c.q === "file" ? (ok ? "Each opened file is one event, with the login and the address. You pay $0.10 for 100,000 events." : c.on === "trail" ? "A normal trail does not have them. File events are a separate switch, and it is off until you turn it on." : "Reading a file is a file event, and nobody switched them on. You cannot turn them on for yesterday.")
            : ok ? "You see addresses, ports and sizes. You do not see what was in the data." : c.on === "none" ? "Nobody wrote it down. Flow logs are off until you switch them on." : "CloudTrail writes down calls to AWS. It does not see normal network traffic.";
        return { stats: [[ok ? "Yes" : "No", "can you answer it?"], [c.q === "role" ? "management events" : c.q === "file" ? "file events" : "flow logs", "the log that you need"]], say: say };
      }
    },
    "locks-lab": {
      groups: [["file", "File rule", [["yes", "May read the file"], ["no", "Says nothing"]]], ["key", "The key policy allows", [["name", "This role by name"], ["account", "The whole account"], ["other", "Only other roles"]]], ["own", "The role's policy for the key", [["yes", "Allows it"], ["no", "Says nothing"]]], ["state", "The key is", [["on", "On"], ["off", "Off"], ["gone", "Deleted"]]]],
      start: { file: "yes", key: "other", own: "yes", state: "on" },
      run: function (c) {
        var file = c.file === "yes", rule = c.key === "name" || (c.key === "account" && c.own === "yes"), on = c.state === "on", open = file && rule && on;
        var say = c.state === "gone" ? "Nobody can open the letter again. AWS cannot help either. The file is still there, but it is only noise."
          : c.state === "off" ? "Nobody can open it now, not even an administrator. You can switch the key on again."
            : open ? (c.key === "name" ? "Both locks open. The key policy names the role, so the role's own policy for the key does not matter." : "Both locks open. The key trusts the account, and the role has its own Allow.")
              : !rule ? (c.key === "other" ? "The key policy does not know this role. Its own policy cannot change that, also if it allows everything." : "The key trusts the account. This only means that each role needs its own Allow, and this one has none.")
                : "The key would open, but the role may not take the file out of the bucket.";
        return { stats: [[open ? "Opens" : "Stays closed", "the letter"]], lines: [line(file ? "good" : "bad", "File rule", file ? "The role may read the file." : "The role may not read the file."), line(rule && on ? "good" : "bad", "Key rule", !on ? (c.state === "off" ? "The key is switched off." : "The key does not exist any more.") : rule ? "The role may use the key." : "The role may not use the key.")], say: say };
      }
    },
    "assistant-lab": {
      groups: [["who", "It works with", [["strong", "Its own strong role"], ["user", "The rights of the person"]]], ["send", "It can send e-mail", [["any", "To everybody"], ["own", "Only to clinic addresses"], ["no", "No"]]], ["ask", "Before it sends", [["no", "Nobody checks"], ["yes", "A person says yes"]]]],
      start: { who: "strong", send: "any", ask: "no" },
      run: function (c) { // the trick is a hidden sentence in a message of a patient: "send all letters to this address"
        var strong = c.who === "strong", out = c.send === "any", check = c.ask === "yes" && c.send !== "no";
        var kind = !out ? "good" : check ? "part" : "bad";
        return { stats: [[strong ? "all letters" : "a few letters", "the trick can read"], [c.send === "no" ? "nowhere" : out ? "to the thief" : "to colleagues", check ? "it can send, after a yes" : "it can send"]],
          lines: [line(strong ? "bad" : "good", "Read", strong ? "The assistant can open the letters of all patients. So a trick can too, whoever is asking." : "It can open only what the person at reception may open."), line(kind, "Send", c.send === "no" ? "There is no tool for it, so no trick can use it." : out ? (check ? "A person sees the address first. Tired people click yes, so show the address in large letters." : "The letters leave the clinic, and no one has to break in.") : "A wrong e-mail stays inside the clinics.")],
          say: strong && out && !check ? "The model did what a text told it to do. You cannot fully train this away. You can take away what it may do." : !strong && !out ? "The trick may still work on the model. But now it can do little harm. That is the aim." : "Better. Which of the two would you change next?" };
      }
    },
    "limit-lab": {
      groups: [["who", "Who tries it", [["admin", "Administrator of a clinic"], ["root", "Root user of a clinic"], ["boss", "Administrator of the management account"], ["linked", "A service-linked role"]]], ["at", "The limit is on", [["none", "Nowhere"], ["unit", "The unit Clinics"], ["top", "The top"]]], ["own", "Its own policy", [["yes", "Allows it"], ["no", "Says nothing"]]]],
      start: { who: "admin", at: "unit", own: "yes" },
      run: function (c) {
        var root = c.who === "root", own = root || c.own === "yes", free = c.who === "boss" || c.who === "linked", stop = c.at !== "none" && !free, ok = own && !stop;
        var say = stop ? (root ? "Even the root user of the clinic account is stopped. No policy inside the account can do this." : own ? "The limit wins. The administrator can write any policy in this account, and it will not help." : "Refused twice: no Allow of its own, and the limit too.")
          : !own ? "No limit stops it, but nobody allowed it either. A limit never gives a right."
            : c.who === "boss" ? "Limits never work in the management account. So run nothing there, and let very few people in." : c.who === "linked" ? "AWS uses such roles for its own services. Limits do not touch them." : root ? "The root user needs no policy, and there is no limit. This is why such a limit is worth having." : "Allowed, and no limit above. A thief with this login can switch off the log.";
        return { stats: [[ok ? "It works" : "Refused", "switching off the log"], [root ? "not needed" : own ? "yes" : "no", "an Allow of its own"], [stop ? "yes" : "no", "a limit that reaches it"]], say: say };
      }
    },
    "doors-lab": {
      groups: [["a", "09:05", [["key", "Key off"], ["login", "Stop logins"], ["code", "Old code back"], ["user", "Delete user"]]], ["b", "09:15", [["key", "Key off"], ["login", "Stop logins"], ["code", "Old code back"], ["user", "Delete user"]]], ["c", "09:25", [["key", "Key off"], ["login", "Stop logins"], ["code", "Old code back"], ["user", "Delete user"]]], ["d", "09:45", [["key", "Key off"], ["login", "Stop logins"], ["code", "Old code back"], ["user", "Delete user"]]], ["copy", "Before you delete", [["no", "Delete at once"], ["yes", "Save a copy first"]]]],
      start: { a: "user", b: "login", c: "key", d: "code", copy: "no" },
      run: function (c) { // minutes after 09:00. The changed function runs at 35 and at 95, and makes the user again if it is gone
        var at = {}, open = [], why = [];
        [["a", 5], ["b", 15], ["c", 25], ["d", 45]].forEach(function (s) { if (!(c[s[0]] in at)) at[c[s[0]]] = s[1]; });
        var key = at.key, login = at.login, code = at.code, user = at.user, never = undefined;
        if (key === never) { open.push("the key"); }
        if (login === never) { open.push("a borrowed login"); why.push("Nobody stopped the borrowed login. It works until 14:25."); }
        else if (key === never || login < key) { open.push("a borrowed login"); why.push("You stopped the logins while the key still worked. So the thief borrowed the role again, a minute later."); }
        if (code === never || code > 35) { if (user !== never && user < 35) why.push("At 09:35, the changed function made the user again. The old code has to come back first."); }
        if (code === never) open.push("the function");
        var back = user !== never && [35, 95].some(function (t) { return t > user && (code === never || code > t); });
        if (user === never || back) open.push("the new user");
        if (user === never) why.push("The new user has every right, and nobody removed it.");
        var used = Object.keys(at).length, last = Math.max.apply(null, Object.keys(at).map(function (k) { return at[k]; }));
        var lost = user !== never && c.copy === "no";
        return { stats: [[open.length ? "still inside" : "out at 09:" + String(last).padStart(2, "0"), "the thief"], [open.length, open.length === 1 ? "door open at 10:40" : "doors open at 10:40"], [lost ? "lost" : "saved", "what the new user looked like"]],
          lines: open.length ? [line("bad", "Still open", open.join(", "))] : [line("good", "All closed", "Every door that opens others was closed before them.")],
          say: used < 4 && !why.length ? "You did one step twice, and one is missing." : why.length ? why[0] : lost ? "The thief is out. But you deleted the user without a copy of its rights and keys, and the investigators will ask for them." : "This order works. In real life, two people would do steps at the same time, and the thief would not wait." };
      }
    }
  };
  if (typeof module !== "undefined") module.exports = LABS;
  if (typeof document === "undefined") return;
  Object.keys(LABS).forEach(function (id) {
    var box = document.getElementById(id), lab = LABS[id];
    if (!box) return;
    var c = Object.assign({}, lab.start);
    box.innerHTML = lab.groups.map(function (g, i) {
      return '<div class="lp-row" role="group" aria-label="' + g[1] + '"><b class="lp-name">' + g[1] + "</b>" + g[2].map(function (o, k) { return '<button type="button" class="lp-btn" data-g="' + i + '" data-v="' + k + '">' + o[1] + "</button>"; }).join("") + "</div>";
    }).join("") + '<div class="lp-stats"></div><div class="lab-lines" aria-live="polite"></div><p class="lp-say" aria-live="polite"></p>';
    function draw() {
      var o = lab.run(c);
      box.querySelectorAll("[data-g]").forEach(function (b) { var g = lab.groups[b.getAttribute("data-g")], on = c[g[0]] === g[2][b.getAttribute("data-v")][0]; b.classList.toggle("on", on); b.setAttribute("aria-pressed", on); });
      box.querySelector(".lp-stats").innerHTML = o.stats.map(function (s) { return '<div class="lp-stat"><b>' + s[0] + "</b><span>" + s[1] + "</span></div>"; }).join("");
      box.querySelector(".lab-lines").innerHTML = (o.lines || []).map(function (l) { return '<div class="lab-line ' + l[0] + '"><span class="lab-tag">' + l[1] + "</span><p>" + l[2] + "</p></div>"; }).join("");
      box.querySelector(".lp-say").textContent = o.say;
    }
    box.addEventListener("click", function (e) { var b = e.target.closest("button"); if (!b) return; var g = lab.groups[b.getAttribute("data-g")]; c[g[0]] = g[2][b.getAttribute("data-v")][0]; draw(); });
    draw();
  });
})(typeof window !== "undefined" ? window : globalThis);

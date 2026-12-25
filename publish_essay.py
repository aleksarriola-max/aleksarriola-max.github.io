"""
Essay publisher for aleksarriola-max.github.io, run by GitHub Actions every day at 9am UTC.

Monday to Saturday: one short essay from essay_queue.json goes to the top of assets/js/essays.js.
Sunday: the next big essay from essays/big.json (its page is already in essays/<slug>/) goes to assets/js/big-essays.js.
If no big one is ready on a Sunday, a short one goes out instead, so there is never an empty day.

It also keeps the days different from each other: it looks a few places ahead in the queue and picks an essay
with another topic and another project than the last ones. Anything too close to a published essay is dropped.
The rules for writing are in ESSAY_RULES.md.
"""

import glob, html, json, math, os, re, sys
from collections import Counter
from datetime import date

QUEUE_FILE = "essay_queue.json"
ESSAYS_FILE = "assets/js/essays.js"
STATE_FILE = "essay_state.json"
BIG_FILE = "essays/big.json"
BIG_JS = "assets/js/big-essays.js"
HEADER = "/* Published essays, newest first. Maintained by publish_essay.py — do not hand-edit the JSON shape. */\n"
# The older projects, written by hand. Every new one published on the site adds itself from portfolio/projects/*.json.
PROJECTS = {"Orcen Tax": "orcen-tax", "Orcen": "orcen-valuation-kit", "OpsFlow": "opsflow", "Red-Flag Scanner": "", "Health Scanner": "", "Lifeline": "lifeline", "PitMind": "pitmind",
            "Tallyhound": "tallyhound", "StoryForge": "storyforge", "MissionMind": "missionmind", "MatchMind": "matchmind", "DeepBook": "deepbook-market-os",
            "Outsette": "outsette", "Adaptive Funding": "adaptive-funding-engine", "Mercado": "mercado-bruma"}
for _f in sorted(glob.glob("portfolio/projects/*.json")):
    with open(_f, encoding="utf-8") as _h:
        _p = json.load(_h)
    if _p["slug"] not in PROJECTS.values():
        PROJECTS[_p["title"]] = _p["slug"]
STOP = set("the a an and or but of to in on for with that this it is was are were be been i my me you your they them their not no as at by from what when which who how if than then so do does did have has had can could would should will one more most every each into out up about there here because only just also its it’s i’m don’t isn’t we our us he she his her".split())


def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE) as f:
            return json.load(f)
    return {"next_index": 0}


def save_state(state):
    with open(STATE_FILE, "w") as f:
        json.dump(state, f, indent=2)


def today_label():
    # Stamp the real publish date so essays never show stale queued dates.
    return date.today().strftime("%B %d, %Y").replace(" 0", " ")


def load_essays():
    with open(ESSAYS_FILE, encoding="utf-8") as f:
        src = f.read()
    m = re.search(r"window\.ESSAYS\s*=\s*(\[.*\]);?\s*$", src, re.S)
    if not m:
        print(f"ERROR: could not parse {ESSAYS_FILE}")
        sys.exit(1)
    return json.loads(m.group(1))


def save_essays(essays):
    with open(ESSAYS_FILE, "w", encoding="utf-8") as f:
        f.write(HEADER)
        f.write("window.ESSAYS = " + json.dumps(essays, ensure_ascii=False, indent=1) + ";\n")


def body_paragraphs(body_html):
    """Queue bodies are HTML (<p>…</p>); the page renders plain-text paragraphs."""
    parts = re.findall(r"<p[^>]*>(.*?)</p>", body_html, re.S) or [body_html]
    out = []
    for p in parts:
        text = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", p))).strip()
        if text:
            out.append(text)
    return out


def words(text):
    return Counter(w for w in re.findall(r"[a-záéíóúñ’']+", text.lower().replace("'", "’")) if len(w) > 2 and w not in STOP)


def alike(a, b):
    """0 = nothing in common, 1 = the same words."""
    dot = sum(n * b[w] for w, n in a.items())
    return dot / (math.sqrt(sum(n * n for n in a.values())) * math.sqrt(sum(n * n for n in b.values())) or 1)


def projects(text):
    found = {p for p in PROJECTS if p in text}
    return found - {"Orcen"} if "Orcen Tax" in found else found


def about(essay, text):
    """The project an essay is about: said in the queue, or the first one it names."""
    if essay.get("project"):
        return essay["project"]
    named = sorted(projects(text), key=text.find)
    return next((PROJECTS[n] for n in named if PROJECTS[n]), "")


def closest(text, published):
    """(how alike, title) of the published essay most like this one."""
    w = words(text)
    return max(((alike(w, words(" ".join(e["body"]))), e["title"]) for e in published), default=(0, ""))


def pick(queue, idx, essays):
    """Position of the best next essay: another topic than yesterday, another project than the last three, not a repeat."""
    recent = set().union(*[projects(" ".join(e["body"])) for e in essays[:3]]) if essays else set()
    last = essays[0]["tag"] if essays else ""
    best, best_score = idx, 99
    for i in range(idx, len(queue)):
        text = " ".join(body_paragraphs(queue[i]["body"]))
        mine = about(queue[i], text)
        score = 2 * bool(projects(text) & recent or mine and mine in [e.get("project") for e in essays[:3]]) + 1.5 * (queue[i]["category"] == last) + (i - idx) * .1
        if score < best_score:
            best, best_score = i, score
    return best


def publish_short():
    with open(QUEUE_FILE, encoding="utf-8") as f:
        queue = json.load(f)
    state, essays = load_state(), load_essays()
    while state["next_index"] < len(queue):
        idx = state["next_index"]
        i = pick(queue, idx, essays)
        # what goes out takes the next place in the queue, so next_index keeps meaning "how many are gone"
        queue.insert(idx, queue.pop(i))
        essay = queue[idx]
        state["next_index"] = idx + 1
        body, title = body_paragraphs(essay["body"]), html.unescape(essay["title"])
        if any(e["id"] == essay["id"] for e in essays):
            print(f"Essay {essay['id']} is already published; skipping it.")
            continue
        near, other = closest(" ".join(body), essays)
        if near > .5 or any(e["title"].lower() == title.lower() for e in essays):
            print(f"::warning::Dropped “{title}”: too close to “{other}” ({near:.2f})")
            continue
        new = {"id": essay["id"], "tag": essay["category"], "date": today_label(), "title": title, "body": body}
        if about(essay, " ".join(body)):
            new["project"] = about(essay, " ".join(body))
        essays.insert(0, new)
        save_essays(essays)
        print(f"Published essay {essay['id']}: {title}")
        break
    else:
        print("::warning::The queue of short essays is empty.")
    with open(QUEUE_FILE, "w", encoding="utf-8") as f:
        json.dump(queue, f, ensure_ascii=False, indent=2)
    save_state(state)
    left = len(queue) - state["next_index"]
    print(f"{left} short essays left")
    if left < 8:
        print(f"::warning::Only {left} short essays left")


def publish_big():
    """True if a big essay went out."""
    if not os.path.exists(BIG_FILE):
        return False
    with open(BIG_FILE, encoding="utf-8") as f:
        big = json.load(f)
    nxt = next((b for b in big if not b.get("date") and os.path.exists(f"essays/{b['slug']}/index.html")), None)
    if not nxt or any(b.get("date") == today_label() for b in big):
        return False
    nxt["date"] = today_label()
    save_big(big)
    left = sum(1 for b in big if not b.get("date"))
    print(f"Published the Sunday essay: {nxt['title']}. {left} left")
    if left < 2:
        print(f"::warning::Only {left} big essays left")
    return True


def save_big(big):
    with open(BIG_FILE, "w", encoding="utf-8") as f:
        json.dump(big, f, ensure_ascii=False, indent=1)
        f.write("\n")
    out = sorted((b for b in big if b.get("date")), key=lambda b: to_date(b["date"]), reverse=True)
    with open(BIG_JS, "w", encoding="utf-8") as f:
        f.write("/* The Sunday essays already out, newest first. Written by publish_essay.py from essays/big.json. */\nwindow.BIG_ESSAYS = " + json.dumps(out, ensure_ascii=False, indent=1) + ";\n")


def to_date(label):
    from datetime import datetime
    return datetime.strptime(label, "%B %d, %Y")


def check():
    """python publish_essay.py check — what is waiting, and whether any of it repeats."""
    with open(QUEUE_FILE, encoding="utf-8") as f:
        queue = json.load(f)
    essays, idx, bad = load_essays(), load_state()["next_index"], 0
    seen = list(essays)
    for q in queue[idx:]:
        body = body_paragraphs(q["body"])
        near, other = closest(" ".join(body), seen)
        flag = "REPEATS" if near > .5 else ""
        bad += bool(flag)
        print(f"{q['id']:>5} {q['category'][:7]:<8} {near:.2f} {flag:<8} {html.unescape(q['title'])}  |  {', '.join(sorted(projects(' '.join(body)))) or '-'}  |  nearest: {other}")
        seen.append({"title": html.unescape(q["title"]), "body": body})
    print(f"{len(queue) - idx} waiting, {bad} repeat something")
    sys.exit(1 if bad else 0)


def coverage():
    """python publish_essay.py projects — how many essays each project has. The ones with none are the next to write."""
    with open(QUEUE_FILE, encoding="utf-8") as f:
        queue = json.load(f)[load_state()["next_index"]:]
    out, wait, big = Counter(e.get("project") for e in load_essays()), Counter(), Counter()
    for q in queue:
        wait[about(q, " ".join(body_paragraphs(q["body"])))] += 1
    if os.path.exists(BIG_FILE):
        with open(BIG_FILE, encoding="utf-8") as f:
            big = Counter(b.get("project") for b in json.load(f))
    print("project                    out  waiting  Sunday")
    for s in sorted({s for s in PROJECTS.values() if s}, key=lambda s: (out[s] + wait[s] + big[s], s)):
        print(f"{s:<26} {out[s]:>3}  {wait[s]:>7}  {big[s]:>6}{'   <- WRITE ABOUT THIS ONE' if not out[s] + wait[s] + big[s] else ''}")


if __name__ == "__main__":
    if "projects" in sys.argv:
        coverage()
        sys.exit(0)
    if "check" in sys.argv:
        check()
    if date.today().weekday() != 6 or not publish_big():
        publish_short()

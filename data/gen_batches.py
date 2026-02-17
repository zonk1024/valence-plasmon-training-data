#!/usr/bin/env python3
"""Generate all 8 new Plasmon training batches. Compact generator approach."""
import json, os, random, itertools

BASE = os.path.expanduser("~/projects/valence-plasmon/data")
random.seed(42)
total = 0

def write_jsonl(relpath, examples):
    global total
    path = os.path.join(BASE, relpath)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f:
        for ex in examples:
            f.write(json.dumps(ex, ensure_ascii=False) + '\n')
    total += len(examples)
    print(f"  {len(examples):>3} examples → {relpath}")

def D(text, output, fmt="general"):
    return {"input": f"[DECOMPOSE] {text}", "output": output, "format": fmt, "source_article": "synthetic"}

def C(inp, output, scale="natural"):
    return {"input": inp, "output": output, "scale": scale, "source_nodes": []}

def Q(inp, output, qtype="context_retrieval", nodes=None):
    r = {"input": inp, "output": output, "type": qtype}
    if nodes: r["expected_answer_nodes"] = nodes
    return r

# ═══════════════════════════════════════════════════════════════
# Helper: generate decompose examples from compact (text, triples_list) format
# ═══════════════════════════════════════════════════════════════
def make_triples(triples, **kwargs):
    """Build output string from list of (s,p,o,conf,source,weight[,note]) tuples."""
    parts = []
    for t in triples:
        s, p, o = t[0], t[1], t[2]
        conf = t[3] if len(t) > 3 else "high"
        src = t[4] if len(t) > 4 else "Conversation"
        wt = t[5] if len(t) > 5 else 0.85
        note = t[6] if len(t) > 6 else None
        line = f"({s}, {p}, {o}) [confidence:{conf}, source:{src}, weight_hint:{wt}"
        if note:
            line += f", note:{note}"
        for k,v in kwargs.items():
            line += f", {k}:{v}"
        line += "]"
        parts.append(line)
    return "\n".join(parts)

def mt(triples, **kw):
    return make_triples(triples, **kw)

# ═══════════════════════════════════════════════════════════════
# BATCH 6: Decompose Edge Cases
# ═══════════════════════════════════════════════════════════════
print("\n=== DECOMPOSE BATCH 6: Edge Cases ===")
b6 = []

# Category: Ambiguous
ambiguous_data = [
    ("I saw her duck", [("speaker","saw","her duck","low","Conversation",0.5,"ambiguous—animal or action")]),
    ("The chicken is ready to eat", [("chicken","is_ready_for","eating","medium","Conversation",0.6,"ambiguous—eating or being eaten")]),
    ("Visiting relatives can be boring", [("visiting relatives","can_be","boring","medium","Conversation",0.6,"ambiguous—activity or people who visit")]),
    ("They are cooking apples", [("they","are_cooking","apples","medium","Conversation",0.6,"ambiguous—action or apple variety")]),
    ("I need to go to the bank", [("speaker","needs_to_go_to","bank","high","Conversation",0.7,"ambiguous—financial or river")]),
    ("Time flies like an arrow", [("time","flies_like","an arrow","medium","Conversation",0.6,"metaphorical/idiomatic")]),
    ("The old man the boats", [("old people","man","boats","medium","Conversation",0.5,"garden-path sentence")]),
    ("We should table this discussion", [("speaker","suggests","postponing discussion","high","Conversation",0.7,"'table' means postpone in US English")]),
    ("He gave her cat food", [("he","gave_her","cat food","medium","Conversation",0.6,"ambiguous—food for cat or cat as food")]),
    ("She told him that she would leave", [("she","told_him","she would leave","high","Conversation",0.8,"unclear timeline")]),
    ("Flying planes can be dangerous", [("flying planes","can_be","dangerous","medium","Conversation",0.6,"ambiguous—piloting or planes in flight")]),
    ("The professor said the student was brilliant", [("professor","said","student was brilliant","high","Conversation",0.8,"attribution clear, sincerity unknown")]),
]
for text, triples in ambiguous_data:
    b6.append(D(text, mt(triples), "ambiguous"))

# Category: Corrections
correction_data = [
    ("The server is running fine. Actually wait, it's been down since 3am.",
     [("server","status","down","high","Conversation",0.9),("server","previously_reported_as","running fine","low","Conversation",0.2,"corrected")]),
    ("We're using MySQL. No sorry, Postgres. Switched last month.",
     [("team","uses","Postgres","high","Conversation",0.9),("team","previously_used","MySQL","high","Conversation",0.8),("switch","happened","last month","high","Conversation",0.85)]),
    ("Revenue up 20%. Actually that was Q2. Q3 was flat.",
     [("revenue","change_in_Q2","up 20%","high","Conversation",0.85),("revenue","change_in_Q3","flat","high","Conversation",0.9,"corrected")]),
    ("Feature ships Monday. Wait, PM said Wednesday.",
     [("feature","ships_on","Wednesday","high","Conversation",0.9,"updated"),("feature","previously_planned","Monday","high","Conversation",0.7,"superseded")]),
    ("John leads backend. Oh, that's old—Sarah took over.",
     [("Sarah","leads","backend team","high","Conversation",0.9),("John","previously_led","backend team","high","Conversation",0.7,"outdated")]),
    ("Python 3.9 minimum. Actually we bumped to 3.11 last sprint.",
     [("project","minimum_python","3.11","high","Conversation",0.9,"corrected"),("project","previous_minimum","3.9","high","Conversation",0.7)]),
    ("It's a monolith. Well, auth is separate. Transitioning to microservices.",
     [("system","architecture","mostly monolith","high","Conversation",0.85),("auth service","is_separate","true","high","Conversation",0.9),("system","transitioning_to","microservices","medium","Conversation",0.7)]),
    ("Costs $5k/mo. No wait, $12k after GPU instances.",
     [("costs","current","~$12k/month","high","Conversation",0.9,"corrected"),("costs","previous","$5k/month","high","Conversation",0.7),("GPU instances","increased","costs","high","Conversation",0.85)]),
    ("Docker isn't a VM. It uses containerization—shares host kernel.",
     [("Docker","is_not_a","VM","high","Conversation",0.9),("Docker","uses","containerization","high","Conversation",0.95),("containerization","shares","host kernel","high","Conversation",0.9)]),
    ("OAuth2 is authorization, not authentication. OIDC adds auth on top.",
     [("OAuth2","is_for","authorization","high","Conversation",0.9),("OAuth2","is_not_for","authentication","high","Conversation",0.9),("OIDC","adds","authentication","high","Conversation",0.9),("OIDC","built_on","OAuth2","high","Conversation",0.85)]),
    ("NoSQL isn't schemaless. It's schema-on-read vs schema-on-write.",
     [("NoSQL","is_not","truly schemaless","high","Conversation",0.85),("NoSQL","uses","schema-on-read","high","Conversation",0.85)]),
    ("GraphQL doesn't replace REST—different paradigm for different use cases.",
     [("GraphQL","does_not_replace","REST","high","Conversation",0.85),("GraphQL","is_a","different paradigm","high","Conversation",0.9)]),
    ("K8s doesn't include service mesh by default. Need Istio or Linkerd.",
     [("Kubernetes","lacks_by_default","service mesh","high","Conversation",0.9),("Istio","provides","service mesh for K8s","high","Conversation",0.85),("Linkerd","provides","service mesh for K8s","high","Conversation",0.85)]),
]
for text, triples in correction_data:
    b6.append(D(text, mt(triples), "correction"))

# Category: Hedged
hedged_data = [
    ("I think the API might support batch requests, but I'm not sure.", [("API","might_support","batch requests","low","Conversation",0.4,"speaker uncertain")]),
    ("Supposedly v1 deprecated by EOY, but unconfirmed.", [("v1","possibly_deprecated_by","end of year","low","Conversation",0.3,"unconfirmed rumor")]),
    ("Test coverage probably 60-70%, give or take.", [("test coverage","approximately","60-70%","medium","Conversation",0.6,"estimate")]),
    ("Seems like React is go-to, though some use Vue.", [("org","primarily_uses","React","medium","Conversation",0.7),("some teams","use","Vue","medium","Conversation",0.6)]),
    ("Heard the outage was DNS. Don't quote me.", [("outage","possibly_caused_by","DNS","low","Conversation",0.4,"secondhand")]),
    ("Last I checked, deploy takes 20 min. Might have changed.", [("deployment","duration","~20 minutes","medium","Conversation",0.5,"potentially outdated")]),
    ("Hired around 50 people last quarter? Somewhere in that range.", [("company","hired_approximately","50 last quarter","medium","Conversation",0.5,"approximate")]),
    ("Could be memory leak or connection pool. Hard to say without profiling.", [("issue","possible_cause","memory leak","low","Conversation",0.4),("issue","possible_cause","connection pool","low","Conversation",0.4),("diagnosis","requires","profiling","medium","Conversation",0.7)]),
    ("My gut says bottleneck is serialization, but I could be wrong.", [("bottleneck","possibly_in","serialization","low","Conversation",0.5,"intuition only")]),
    ("Fairly confident the license allows commercial use, but check legal.", [("license","probably_allows","commercial use","medium","Conversation",0.65,"not verified")]),
    ("The migration should be straightforward... famous last words.", [("migration","expected_to_be","straightforward","medium","Conversation",0.5,"speaker hedging with humor")]),
    ("I want to say it was Tuesday? Maybe Wednesday. Definitely this week.", [("event","happened","Tuesday or Wednesday this week","medium","Conversation",0.6,"uncertain on exact day")]),
]
for text, triples in hedged_data:
    b6.append(D(text, mt(triples), "hedged"))

# Category: Sarcasm
sarcasm_data = [
    ("Oh great, another meeting that could have been an email.", [("speaker","views_meeting_as","unnecessary","high","Conversation",0.85,"sarcastic")]),
    ("Sure, rewrite in Rust. Only six months.", [("speaker","skeptical_of","Rust rewrite","high","Conversation",0.85,"sarcastic")]),
    ("Yeah, what our codebase really needs is another framework.", [("speaker","opposes","adding framework","high","Conversation",0.85,"sarcastic")]),
    ("Love how CI takes 45 minutes. Real productivity booster.", [("CI","duration","45 minutes","high","Conversation",0.9),("speaker","views_CI_as","too slow","high","Conversation",0.85,"sarcastic")]),
    ("Nothing says 'agile' like 200-page requirements doc.", [("requirements","length","200 pages","medium","Conversation",0.7),("speaker","views_as","not agile","high","Conversation",0.85,"sarcastic")]),
    ("Only 47 dependencies for a todo app. Impressive.", [("todo app","dependencies","47","high","Conversation",0.8),("speaker","views_as","excessive","high","Conversation",0.85,"sarcastic")]),
    ("Everything is fine. \U0001f525\U0001f525\U0001f525", [("situation","status","not fine","high","Conversation",0.85,"sarcastic—emojis contradict")]),
    ("Sure, 'temporary' fix. 3 years in prod.", [("fix","labeled","temporary","high","Conversation",0.7),("fix","in_prod_for","3 years","high","Conversation",0.9),("fix","effectively","permanent","high","Conversation",0.85)]),
    ("Error just says 'Something went wrong'. Super helpful.", [("error message","content","Something went wrong","high","Observation",0.9),("error","helpfulness","very low","high","Conversation",0.85,"sarcastic")]),
    ("Let's add another abstraction layer. That always helps. (It doesn't.)", [("speaker","opposes","adding abstraction","high","Conversation",0.85,"sarcastic")]),
    ("Zero downtime deploy they said. Fun for the whole family they said.", [("zero downtime deploy","outcome","likely failed","high","Conversation",0.8,"sarcastic implies failure")]),
    ("We're agile now! *sends 47-page sprint doc*", [("team","claims","agile","high","Conversation",0.7),("sprint doc","length","47 pages","high","Conversation",0.8),("speaker","implies","not truly agile","high","Conversation",0.85)]),
]
for text, triples in sarcasm_data:
    b6.append(D(text, mt(triples), "sarcasm"))

# Category: Questions-as-statements
rhetorical_data = [
    ("Isn't Redis single-threaded?", [("Redis","is","single-threaded","medium","Conversation",0.7,"rhetorical implying yes")]),
    ("Don't we already have a caching layer?", [("system","has","caching layer","medium","Conversation",0.7,"speaker believes yes")]),
    ("Wasn't deadline supposed to be Friday?", [("deadline","was_supposed_to_be","Friday","medium","Conversation",0.7)]),
    ("Shouldn't we use prepared statements?", [("recommendation","use","prepared statements","high","Conversation",0.8,"rhetorical")]),
    ("Didn't team agree on TypeScript for new services?", [("team","agreed","TypeScript for new services","medium","Conversation",0.7)]),
    ("Isn't that endpoint deprecated?", [("endpoint","possibly_deprecated","true","medium","Conversation",0.6)]),
    ("Aren't we over budget?", [("project","possibly_over_budget","true","medium","Conversation",0.6)]),
    ("Wasn't there a postmortem about this last quarter?", [("similar issue","had_postmortem","last quarter","medium","Conversation",0.6)]),
    ("Didn't we just deprecate that library?", [("library","possibly_deprecated","recently","medium","Conversation",0.6)]),
    ("Shouldn't the load balancer handle that?", [("load balancer","should_handle","this","medium","Conversation",0.7,"rhetorical")]),
    ("Doesn't that violate our SLA?", [("action","possibly_violates","SLA","medium","Conversation",0.7)]),
    ("Aren't we supposed to be using feature flags?", [("team","should_use","feature flags","medium","Conversation",0.7)]),
]
for text, triples in rhetorical_data:
    b6.append(D(text, mt(triples), "rhetorical"))

# Category: Messy/informal
messy_data = [
    ("tbh the api is kinda broken rn, returns 500s randomly. prod only tho, staging fine",
     [("API","has_issue","random 500s","high","Conversation",0.85),("issue","affects","production only","high","Conversation",0.85),("staging","status","working","high","Conversation",0.85)]),
    ("lol shipped without tests again. jake says its fine bc hotfix",
     [("team","shipped_without","tests","high","Conversation",0.85),("jake","justification","it's a hotfix","medium","Conversation",0.6)]),
    ("so the db is 95% full and nobody set up alerts?? cool cool cool",
     [("database","capacity","~95%","high","Conversation",0.85),("alerts","status","not configured","high","Conversation",0.8)]),
    ("idk if related but memory spiked right after new cron job deploy",
     [("memory","spiked_after","cron job deploy","high","Observation",0.85),("cron job","possibly_caused","memory spike","medium","Conversation",0.6)]),
    ("@channel URGENT payments broken. stripe webhook 401. pls look ASAP",
     [("payments","status","broken","high","Conversation",0.95),("Stripe webhook","returning","401","high","Conversation",0.95),("priority","level","urgent","high","Conversation",0.95)]),
    ("nvm figured it out. CORS thing. added header, works now",
     [("issue","was","CORS","high","Conversation",0.9),("fix","action","added header","high","Conversation",0.9),("issue","status","resolved","high","Conversation",0.95)]),
    ("prod DB 14.2, staging 15.1, dev 16.0. yes this is bad",
     [("prod DB","version","14.2","high","Conversation",0.9),("staging DB","version","15.1","high","Conversation",0.9),("dev DB","version","16.0","high","Conversation",0.9)]),
    ("just pushed a fix, lmk if it works. if not ill look tmrw",
     [("speaker","pushed","a fix","high","Conversation",0.9),("speaker","requests","feedback","high","Conversation",0.85)]),
    ("ugh build broken again. 3rd time this week. always the linter",
     [("build","status","broken","high","Conversation",0.9),("frequency","this_week","3rd time","high","Conversation",0.85),("usual cause","is","linter","high","Conversation",0.8)]),
    ("can someone remind me do we use semver or date-based",
     [("speaker","asking_about","versioning scheme","high","Conversation",0.9)]),
    ("whoever wrote this code owes me an apology and a beer",
     [("code","quality","poor","high","Conversation",0.85,"inferred from frustration")]),
    ("merged. lgtm. 🚀", [("PR","status","merged and approved","high","Conversation",0.9)]),
]
for text, triples in messy_data:
    b6.append(D(text, mt(triples), "messy"))

# Category: Minimal/edge
edge_data = [
    (".", "No extractable triples. [note:input too minimal]"),
    ("", "No extractable triples. [note:empty input]"),
    ("???", "No extractable triples. [note:unclear, possibly confusion]"),
    ("same", "No extractable triples. [note:agreement without context]"),
    ("TBD", "(something, status, to be determined) [confidence:low, source:Conversation, weight_hint:0.3, note:no context]"),
    ("LGTM ship it", "(something, approval_status, approved) [confidence:high, source:Conversation, weight_hint:0.85, note:no subject context]"),
    ("Yes and no.", "No extractable triples. [note:ambivalent without context]"),
    ("It depends.", "No extractable triples. [note:conditional without context]"),
    ("Works on my machine", "(issue, not_reproducible_on, speaker's machine) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("+1", "No extractable triples. [note:agreement/vote without context]"),
    ("👍", "No extractable triples. [note:emoji-only approval]"),
    ("k", "No extractable triples. [note:minimal acknowledgment]"),
]
for text, output in edge_data:
    b6.append(D(text, output, "edge"))

# Category: Complex logic
logic_data = [
    ("It's not that the system can't handle it, it's that it shouldn't have to.",
     [("system","can_handle","the load","high","Conversation",0.85),("speaker","believes","system should not need to","high","Conversation",0.85)]),
    ("Nobody doesn't like the new UI. Except maybe Dave.",
     [("new UI","generally_liked","true","high","Conversation",0.8),("Dave","might_not_like","new UI","medium","Conversation",0.6)]),
    ("Unless mistaken, contract requires 99.9%, not 99.99%.",
     [("contract","requires","99.9% uptime","medium","Conversation",0.75),("contract","does_not_require","99.99%","medium","Conversation",0.7)]),
    ("Wouldn't say it's not working. Wouldn't say it's working well either.",
     [("system","status","partially functional","medium","Conversation",0.6,"working but poorly")]),
    ("Every time we skip code review, something breaks. Without exception.",
     [("skipping review","causes","breakage","high","Conversation",0.9),("code review","prevents","breakage","high","Conversation",0.9)]),
    ("Either fix N+1 queries or add read replicas. Can't do neither.",
     [("option_1","fix","N+1 queries","high","Conversation",0.85),("option_2","add","read replicas","high","Conversation",0.85),("one option","must_be_chosen","true","high","Conversation",0.9)]),
    ("As long as API stays backwards-compatible, internal breaks are fine.",
     [("API","must_be","backwards-compatible","high","Conversation",0.9),("internal changes","allowed_if","API compatible","high","Conversation",0.85)]),
    ("Both options terrible. B is slightly less terrible.",
     [("option_A","quality","terrible","high","Conversation",0.8),("option_B","quality","slightly less terrible","high","Conversation",0.8),("speaker","prefers","B","high","Conversation",0.85)]),
    ("Per spec, null = unknown. Per code, null = crash.",
     [("spec","defines_null_as","unknown","high","Document",0.85),("code","treats_null_as","crash","high","Observation",0.9),("null handling","has","mismatch","high","Inference",0.9)]),
    ("If cache hit rate drops below 80%, scale Redis.",
     [("cache hit rate","threshold","80%","high","Conversation",0.85),("action_if_below","scale_up","Redis","high","Conversation",0.85,"conditional")]),
    ("We can neither confirm nor deny the feature is in development.",
     [("feature","development_status","undisclosed","high","Conversation",0.7,"deliberately evasive")]),
    ("I guess technically it's not a leak if you never free memory.",
     [("system","never_frees","memory","high","Conversation",0.85),("system","has","memory issue","high","Inference",0.9)]),
]
for text, triples in logic_data:
    b6.append(D(text, mt(triples), "complex-logic"))

# Category: Multi-speaker
multi_data = [
    ("Alice: Deploy at 3. Bob: Thought 4? Alice: Changed it this morning.",
     [("deploy","scheduled","3pm","high","Conversation",0.9),("deploy","previously","4pm","high","Conversation",0.7),("change","happened","this morning","high","Conversation",0.85)]),
    ("PM: Need it Friday. Dev: Not realistic. PM: Wednesday? Dev: Doable.",
     [("feature","deadline_rejected","Friday","high","Conversation",0.7),("feature","deadline_agreed","Wednesday","high","Conversation",0.85)]),
    ("CTO: All-in on AWS. VP: GCP contracts? CTO: Let them expire.",
     [("company","strategy","all-in AWS","high","Conversation",0.9),("GCP contracts","plan","let expire","high","Conversation",0.85)]),
    ("Q: Pagination? A: Yes, cursor-based. Q: Offset? A: Removed in v3.",
     [("API","supports","cursor-based pagination","high","Conversation",0.9),("API v3","removed","offset pagination","high","Conversation",0.9)]),
    ("Designer: Blue. PM: Green. CEO: Red. Designer: *quits*",
     [("designer","wanted","blue","high","Conversation",0.8),("PM","wanted","green","high","Conversation",0.8),("CEO","wanted","red","high","Conversation",0.8),("result","was","conflict/frustration","high","Conversation",0.8)]),
    ("Jr: Should I use var? Sr: const. Jr: What about let? Sr: const. Jr: But what if-- Sr: const.",
     [("recommendation","use","const","high","Conversation",0.9,"strong preference from senior")]),
    ("Client: Can we add one small thing? PM: Sure. Dev: That's 3 sprints of work.",
     [("client","requests","one small thing","high","Conversation",0.85),("PM","agreed","yes","high","Conversation",0.8),("dev","estimates","3 sprints","high","Conversation",0.85)]),
    ("Ops: DB is at 90%. Dev: Not our problem. Ops: It will be when it's at 100%.",
     [("database","capacity","90%","high","Conversation",0.9),("dev team","stance","not their problem","high","Conversation",0.7),("ops","warns","will be everyone's problem at 100%","high","Conversation",0.85)]),
]
for text, triples in multi_data:
    b6.append(D(text, mt(triples), "multi-speaker"))

# Category: More varied edge cases
varied_data = [
    ("The documentation says X but the code does Y.",
     [("documentation","says","X","high","Document",0.7),("code","does","Y","high","Observation",0.9),("documentation","contradicts","code","high","Inference",0.85)]),
    ("Monitoring green. Users say broken. Both correct.",
     [("monitoring","shows","green","high","Observation",0.85),("users","report","broken","high","Observation",0.85),("monitoring","inadequate","true","high","Inference",0.8)]),
    ("We need it yesterday.",
     [("deliverable","urgency","overdue/extremely urgent","high","Conversation",0.9,"idiomatic")]),
    ("50% of the time it works every time.",
     [("system","reliability","~50%","medium","Conversation",0.6,"humorous/contradictory")]),
    ("Intern fixed production. Yes, the intern. Yes, production.",
     [("intern","fixed","production","high","Conversation",0.9),("speaker","surprised","true","high","Conversation",0.8)]),
    ("That's technically correct—the best kind of correct.",
     [("statement","is","technically correct","high","Conversation",0.85),("correctness","scope","narrow/pedantic","high","Conversation",0.7)]),
    ("System handles 10k req/s. In theory.",
     [("system","theoretical_throughput","10k req/s","medium","Conversation",0.6,"unproven in practice")]),
    ("Feature done. Pending QA, design review, security audit. So basically not done.",
     [("feature","code_complete","true","high","Conversation",0.85),("feature","pending","QA + design + security","high","Conversation",0.85),("feature","effectively","not done","high","Conversation",0.9)]),
    ("Dropped tables in prod. Test data though! ...mostly.",
     [("tables","dropped_in","production","high","Conversation",0.95),("data","mostly_test","true","medium","Conversation",0.6,"some real data affected")]),
    ("Half want Kafka. Other half has used Kafka.",
     [("Kafka supporters","have_not_used","Kafka","high","Conversation",0.85,"implied"),("Kafka opponents","have_used","Kafka","high","Conversation",0.85)]),
    ("API returns 200 but body says error:true.",
     [("API","returns","HTTP 200","high","Observation",0.9),("body","contains","error flag","high","Observation",0.9),("API","has","misleading status codes","high","Inference",0.85)]),
    ("Microservice. 2M lines of code. 'Micro'.",
     [("service","classified_as","microservice","medium","Conversation",0.5),("service","LOC","2 million","high","Conversation",0.85),("speaker","views_as","not micro","high","Conversation",0.85)]),
    ("JIRA: In Progress. For 6 months.",
     [("ticket","JIRA_status","In Progress","high","Observation",0.85),("ticket","duration","6 months","high","Conversation",0.85),("ticket","effectively","stalled","high","Inference",0.85)]),
    ("Senior: '2 hours'. Three weeks later...",
     [("estimate","was","2 hours","high","Conversation",0.7),("actual","was","3+ weeks","high","Conversation",0.85)]),
    ("Rollback plan: hope. Backup plan: pray.",
     [("rollback plan","status","nonexistent","high","Conversation",0.85,"humorous"),("backup plan","status","nonexistent","high","Conversation",0.85)]),
    ("No comments. Variables: x1, x2, tmp3, asdf.",
     [("code","has_no","comments","high","Observation",0.9),("code","has","poor variable names","high","Observation",0.9),("code","readability","very low","high","Inference",0.9)]),
    ("CEO: AI solves everything. CTO: *pours more coffee*.",
     [("CEO","believes","AI solves everything","high","Conversation",0.7),("CTO","sentiment","skeptical","high","Conversation",0.8,"inferred from reaction")]),
    ("Removed feature nobody used. Now everyone wants it.",
     [("feature","removed_for","low usage","high","Conversation",0.85),("feature","now_requested","widely","high","Conversation",0.85,"ironic")]),
    ("Allegedly supports 10M users. Allegedly.",
     [("system","claimed_capacity","10M users","low","Conversation",0.4,"speaker clearly skeptical")]),
    ("We call it 'eventual consistency'. More like 'eventual'.",
     [("system","uses","eventual consistency","high","Conversation",0.7),("consistency","achieved","very slowly","high","Conversation",0.8,"humorous critique")]),
    ("Don't worry about v1 compat. *checks analytics* Oh. Oh no.",
     [("v1","initially_thought","unused","low","Conversation",0.3),("v1","actually","has significant usage","high","Observation",0.9)]),
    ("I would explain the architecture but I'd need a PhD in archaeology.",
     [("architecture","complexity","very high","high","Conversation",0.8),("architecture","age","very old/legacy","high","Conversation",0.8)]),
    ("Cluster is self-healing! *heals by crashing and restarting*",
     [("cluster","described_as","self-healing","high","Conversation",0.7),("mechanism","is","crash and restart","high","Conversation",0.85)]),
    ("Race condition or universe hates us. Hard to say.",
     [("issue","possible_cause","race condition","medium","Conversation",0.7),("issue","difficult_to_diagnose","true","high","Conversation",0.8)]),
    ("Fix is simple: refactor entire auth system. Simple!",
     [("fix","requires","refactoring entire auth","high","Conversation",0.9),("speaker","sarcastic_about","simplicity","high","Conversation",0.85)]),
    ("Half the team thinks we should use Kafka and the other half has actually used Kafka.",
     [("experience_with_Kafka","correlates_with","opposing Kafka","high","Conversation",0.85)]),
    ("I have no strong feelings. KIDDING. I have MANY.",
     [("speaker","has_strong_opinions","true","high","Conversation",0.85,"initial denial sarcastic")]),
    ("In conclusion, everything on fire. Controlled. Mostly.",
     [("situation","status","problematic but partially controlled","medium","Conversation",0.6)]),
    ("The fix is in prod. Has it been tested? It's being tested in prod.",
     [("fix","in_production","true","high","Conversation",0.9),("fix","tested_in","production only","high","Conversation",0.85,"concerning")]),
    ("Requirements: fast, secure, cheap. Pick two. Actually, pick one.",
     [("requirements","constraint","fast/secure/cheap trilemma","high","Conversation",0.85),("speaker","believes","can only achieve one","high","Conversation",0.8)]),
]
for text, triples in varied_data:
    b6.append(D(text, mt(triples), "edge-case"))

write_jsonl("decompose/batch6-edge-cases.jsonl", b6)

# ═══════════════════════════════════════════════════════════════
# For remaining batches, use the same pattern but more compact
# ═══════════════════════════════════════════════════════════════

# I'll create a helper that generates from compact text,triples pairs
def batch_from_pairs(pairs, fmt, prefix="[DECOMPOSE] "):
    result = []
    for text, triples in pairs:
        if isinstance(triples, str):
            out = triples
        else:
            out = mt(triples)
        if prefix == "[DECOMPOSE] ":
            result.append(D(text, out, fmt))
        else:
            result.append({"input": f"{prefix}{text}" if prefix else text, "output": out, "format": fmt, "source_article": "synthetic"})
    return result

# ═══════════════════════════════════════════════════════════════
# BATCH 7: Decompose Temporal - just create file with content from gen_all.py approach
# We already have the pattern. Let me generate all remaining files using exec with heredoc
# ═══════════════════════════════════════════════════════════════

# Actually let me just generate batch7 inline too with the same compact approach
print("\n=== DECOMPOSE BATCH 7: Temporal ===")
b7 = []
temporal_pairs = [
("Sprint planning Mon 10am, standup daily 9:15, retro Fri 3pm.",
 [("sprint planning","scheduled","Monday 10am"),("standup","scheduled","daily 9:15am"),("retro","scheduled","Friday 3pm")]),
("Deploy window: Tue/Thu 2-4pm PST. No Friday deploys.",
 [("deploy window","days","Tue/Thu"),("deploy window","time","2-4pm PST"),("Friday deploys","policy","not allowed","high","Conversation",0.95)]),
("Board meeting quarterly. Next March 15. Prep 2 weeks before.",
 [("board meeting","frequency","quarterly"),("next meeting","date","March 15"),("prep","starts","2 weeks before")]),
("MVP due March 1. Beta April 15. GA targeting June.",
 [("MVP","deadline","March 1"),("Beta","deadline","April 15"),("GA","target","June","medium","Conversation",0.8)]),
("Contract renewal Sep 30. Decision by Aug 15.",
 [("contract renewal","date","September 30"),("decision deadline","date","August 15")]),
("SOC 2 audit in 6 weeks. Nowhere near ready.",
 [("SOC 2 audit","in","6 weeks"),("readiness","status","not ready")]),
("Company: PHP 2015, Node 2018, Go now.",
 [("company","used","PHP","high","Conversation",0.85),("company","used","Node.js","high","Conversation",0.85),("company","migrating_to","Go")]),
("v1 launched 2019. v2 ground-up rewrite 2021. v3 incremental, last quarter.",
 [("v1","launched","2019"),("v2","launched","2021"),("v2","type","rewrite"),("v3","type","incremental"),("v3","started","last quarter")]),
("First Heroku, then ECS, now K8s. Each migration ~6 months.",
 [("infra","sequence","Heroku > ECS > K8s"),("each migration","duration","~6 months")]),
("Used to deploy manually. Now everything CI/CD.",
 [("deployment","current","CI/CD"),("deployment","previous","manual")]),
("Team was 5 when I joined. Now 30.",
 [("team size","was","5"),("team size","now","30")]),
("Latency 500ms last year. After optimization, 50ms.",
 [("latency","was","500ms"),("latency","now","50ms"),("improvement","factor","10x","high","Inference",0.9)]),
("Tests took 2hrs. Parallelized: 15min.",
 [("tests","was","2 hours"),("tests","now","15 minutes"),("improvement","method","parallelization")]),
("Auth was third-party til prices went up 300%. Now in-house.",
 [("auth","was","third-party"),("price increase","amount","300%"),("auth","now","in-house")]),
("React 18 has concurrent rendering. We're on 17, upgrading next quarter.",
 [("React 18","introduced","concurrent rendering"),("team","version","React 17"),("upgrade","planned","next quarter")]),
("Python 3.12 broke linting. AST module changed. Week to fix.",
 [("Python 3.12","broke","linting"),("cause","was","AST changes"),("fix","duration","one week")]),
("Pinned Node 18 LTS. 20 available but waiting for ecosystem.",
 [("project","node_version","18 LTS"),("Node 20","status","not adopted yet")]),
("Incident lasted 4hrs. RCA took 2 more days.",
 [("incident","duration","4 hours"),("RCA","duration","2 days")]),
("Releases every 2 weeks. Hotfixes anytime with PM approval.",
 [("releases","frequency","biweekly"),("hotfixes","requires","PM approval")]),
("Cache TTL: 5min user, 1hr config, 24hr static.",
 [("cache TTL","user_data","5 min"),("cache TTL","config","1 hour"),("cache TTL","static","24 hours")]),
("DB backups nightly 2am UTC. 30-day retention. Weekly snapshots 1 year.",
 [("backups","schedule","nightly 2am UTC"),("daily retention","period","30 days"),("weekly snapshots","retention","1 year")]),
("Feature specced Jan, dev started Mar (reorg delay), shipped Jul. 3 months late.",
 [("spec","month","January"),("dev start","month","March"),("delay cause","was","reorg"),("shipped","month","July"),("feature","was","3 months late")]),
("Black Friday peaks 6am-2pm EST. Pre-scale 4am. Extra capacity til midnight.",
 [("peak traffic","hours","6am-2pm EST"),("pre-scaling","starts","4am"),("extra capacity","until","midnight")]),
("SLA 99.9% monthly. Actual: 99.95% for 6 months.",
 [("SLA","guarantee","99.9% monthly"),("actual uptime","last_6_months","99.95%")]),
("Estimated 2 sprints. Took 7.",
 [("estimate","was","2 sprints"),("actual","was","7 sprints")]),
("Standup 9am SF = midnight Singapore. Nobody happy.",
 [("standup","SF_time","9am"),("standup","Singapore_time","midnight"),("timezone","causes","dissatisfaction")]),
("GDPR: delete within 30 days. Our process: 45 days. Non-compliant.",
 [("GDPR","requires","deletion within 30 days","high","Document",0.95),("current process","takes","45 days"),("team","compliance","non-compliant","high","Inference",0.9)]),
("Before migration: 3 nines. During: chaos. After: 4 nines.",
 [("uptime","before","99.9%"),("migration","status","chaotic"),("uptime","after","99.99%")]),
("Pre-pandemic in-office. Then remote. Now hybrid 3 days/week.",
 [("work mode","pre-pandemic","in-office"),("work mode","pandemic","remote"),("work mode","current","hybrid 3/week")]),
("Merged PR yesterday. Deploy hasn't gone out.",
 [("PR","merged","yesterday"),("deploy","status","pending")]),
("Disk 60% three days ago. Now 95%. Something writing a lot.",
 [("disk","3_days_ago","60%"),("disk","now","95%"),("unusual writes","detected","true","high","Inference",0.85)]),
("Prod breaks every major release. Tradition.",
 [("prod issues","trigger","major releases"),("pattern","frequency","every time","high","Conversation",0.9)]),
("Memory creeps up all week. Restart Sunday night.",
 [("memory","pattern","increases through week","high","Observation",0.9),("restart","schedule","Sunday night"),("memory leak","likely","true","high","Inference",0.85)]),
("SSL cert expires March 1. Auto-renew 30 days before.",
 [("SSL cert","expires","March 1"),("auto-renewal","timing","30 days before")]),
("Free tier 12 months. Then $99/mo or $999/yr.",
 [("free tier","duration","12 months"),("monthly price","amount","$99"),("annual price","amount","$999")]),
("API key rotates every 90 days. Last rotation Jan 10.",
 [("API key","rotation","every 90 days"),("last rotation","date","January 10")]),
("Alert 2:47am. Ack'd 3:15. Resolved 5:02. Postmortem Thursday.",
 [("alert","fired","2:47am","high","Observation",0.95),("acknowledged","time","3:15am","high","Observation",0.95),("resolved","time","5:02am","high","Observation",0.95),("postmortem","scheduled","Thursday")]),
("Feature deprecated v2.5, soft-removed v3.0, hard-removed v4.0.",
 [("feature","deprecated_in","v2.5","high","Document",0.9),("feature","soft_removed","v3.0","high","Document",0.9),("feature","hard_removed","v4.0","high","Document",0.9)]),
("DST broke scheduler again. Every spring and fall.",
 [("DST","breaks","scheduler"),("frequency","is","every spring and fall")]),
("Token: 1hr. Refresh token: 7 days. Both expire = re-auth.",
 [("access token","TTL","1 hour"),("refresh token","TTL","7 days"),("re-auth","required_when","both expired")]),
("Meeting at 2. Pushed to 2:30. Then 3. Then 'let's do async'.",
 [("meeting","originally","2pm"),("meeting","final","async instead")]),
("Q1 $2.1M. Q2 $2.8M. Q3 $3.4M. Q4 projecting $4M.",
 [("Q1 revenue","amount","$2.1M"),("Q2 revenue","amount","$2.8M"),("Q3 revenue","amount","$3.4M"),("Q4 revenue","projected","$4M","medium","Conversation",0.7)]),
("2020: 100 users. 2021: 1k. 2022: 10k. 2023: plateau at 15k.",
 [("users_2020","count","100"),("users_2021","count","1,000"),("users_2022","count","10,000"),("users_2023","count","15,000"),("growth","plateaued","15,000")]),
("Feature flag: 10% Mon, 25% Wed, 100% Fri if clean.",
 [("flag","Monday","10%"),("flag","Wednesday","25%"),("flag","Friday_target","100%","medium","Conversation",0.8,"conditional")]),
("Onboarding: 3mo backend, 2mo frontend, 4mo infra.",
 [("onboarding","backend","3 months"),("onboarding","frontend","2 months"),("onboarding","infra","4 months")]),
("Legacy system: written 2008, last updated 2014. Afraid to touch.",
 [("legacy","created","2008"),("legacy","last_updated","2014"),("legacy","status","feared")]),
("Velocity 40pts Jan, 25pts Feb. On-call hit hard.",
 [("velocity","January","40 points"),("velocity","February","25 points"),("drop cause","was","on-call")]),
("DB created 2016. Never vacuumed. Wish I was joking.",
 [("database","created","2016"),("database","vacuumed","never")]),
("Running Nov build in prod. It's April.",
 [("production","running","November build"),("production","outdated_by","~5 months","high","Inference",0.9)]),
("Experiment Mar-Jun. Analysis Jul-Aug. Paper submitted Sep.",
 [("experiment","period","March-June"),("analysis","period","July-August"),("paper","submitted","September")]),
("Einstein: special relativity 1905, general 1915. 10 years gap.",
 [("Einstein","special_relativity","1905","high","Document",0.95),("Einstein","general_relativity","1915","high","Document",0.95)]),
("C-14 half-life 5,730 years. Useful to ~50k years.",
 [("Carbon-14","half_life","5,730 years","high","Document",0.95),("C-14 dating","range","~50,000 years","high","Document",0.9)]),
("Moore's Law held ~50 years. Slowing since ~2015.",
 [("Moore's Law","held","~50 years"),("slowing","since","~2015")]),
("Joined Mar 2021. Promoted last June. Considering leaving.",
 [("speaker","joined","March 2021"),("speaker","promoted","last June"),("speaker","considering","leaving","high","Conversation",0.8)]),
("Series A $5M 2020. B $20M 2022. C targeting $50M.",
 [("Series A","amount","$5M"),("Series B","amount","$20M"),("Series C","target","$50M")]),
("Churn 8% Q1. Fixed onboarding, now 3% Q3.",
 [("churn","Q1","8%"),("churn","Q3","3%"),("fix","was","onboarding improvement")]),
("Support tickets doubled after update. 2 weeks to normalize.",
 [("tickets","doubled_after","update"),("recovery","duration","2 weeks")]),
("Migrated 500 tables over 3 weekends: 200, 200, 100+validation.",
 [("migration","total","500 tables"),("duration","weekends","3"),("weekend_1","tables","200"),("weekend_2","tables","200"),("weekend_3","tables","100 + validation")]),
("Code freeze Dec 15 - Jan 3. P0 hotfixes exempt.",
 [("code freeze","start","Dec 15","high","Conversation",0.95),("code freeze","end","Jan 3","high","Conversation",0.95),("P0 hotfixes","exempt","true")]),
("Page load: 8s > 2s (CDN) > 800ms (image opt).",
 [("page load","initial","8s"),("page load","after_CDN","2s"),("page load","after_img_opt","800ms")]),
("Bug in abc123 Mar 5. Caught May 20 release. 2.5mo undetected.",
 [("bug","commit","abc123 March 5"),("bug","caught","May 20"),("undetected","duration","~2.5 months","high","Inference",0.85)]),
("PR open 3 weeks. 47 comments. No approval.",
 [("PR","age","3 weeks"),("PR","comments","47"),("PR","approval","none")]),
("Provisioning: 2 weeks manual. 20min with Terraform.",
 [("provisioning","manual","2 weeks"),("provisioning","Terraform","20 minutes")]),
("Pipeline processes yesterday's data by 6am. Late = stale dashboard.",
 [("pipeline","deadline","6am"),("late pipeline","causes","stale dashboard")]),
("Monorepo > multirepo 2020 > monorepo 2023. Circle of life.",
 [("repo","was","monorepo"),("repo","2020","multirepo"),("repo","2023","monorepo again")]),
("Docker build: 2min local, 8min CI.",
 [("Docker build","local","2 minutes"),("Docker build","CI","8 minutes")]),
("Conference 3 weeks. CFP closed 2 months ago. Speaker notifs last week.",
 [("conference","in","3 weeks"),("CFP","closed","2 months ago"),("notifications","sent","last week")]),
("Built v1 in 2 years. Realized wrong thing in 6mo. Rebuilt in 1yr.",
 [("v1","build_time","2 years"),("wrong product","realized_after","6 months"),("rebuild","duration","1 year")]),
("DB migration 3am Sat. 4hr window. Rollback deadline 5am.",
 [("migration","time","3am Saturday"),("window","duration","4 hours"),("rollback deadline","time","5am")]),
("P50 50ms. P95 200ms. P99 2s. P99 killing us.",
 [("P50","latency","50ms"),("P95","latency","200ms"),("P99","latency","2s"),("P99","assessed_as","problematic")]),
("Started Q2 2024. Due Q4 2024. New ETA Q2 2025. Scope creep.",
 [("project","started","Q2 2024"),("original deadline","was","Q4 2024"),("new ETA","is","Q2 2025"),("cause","is","scope creep")]),
("DNS propagation: usually 15min. Sometimes 48hrs.",
 [("DNS propagation","typical","15 minutes"),("worst case","is","48 hours")]),
("First 1k users: 18mo. Next 10k: 6mo. Next 100k: 3mo.",
 [("first 1k","time","18 months"),("to 10k","time","6 months"),("to 100k","time","3 months")]),
("CI green 9am. Red 9:15. Green 9:30. Red 10. Flaky tests.",
 [("CI","pattern","oscillating green/red","high","Observation",0.9),("cause","is","flaky tests","high","Inference",0.9)]),
("Climate: net zero 2050. 50% reduction 2030. Currently 12% done.",
 [("target","final","net zero 2050","high","Document",0.9),("target","interim","50% by 2030","high","Document",0.9),("progress","current","12%")]),
("Incident: 14:00 deploy, 14:05 alert, 14:22 root cause, 14:25 fix. 30min total.",
 [("deploy","time","14:00","high","Observation",0.95),("alert","time","14:05","high","Observation",0.95),("root cause","found","14:22","high","Observation",0.95),("fix","deployed","14:25","high","Observation",0.95),("total","duration","30 minutes","high","Inference",0.95)]),
("Earth 4.5B yrs. Life 3.8B. Complex life 600M. Humans 300K. Software 70yr.",
 [("Earth","formed","4.5B years ago","high","Document",0.95),("life","appeared","3.8B years ago","high","Document",0.9),("complex life","appeared","600M years ago","high","Document",0.9),("humans","appeared","~300K years ago","high","Document",0.9),("software","age","~70 years")]),
("Bake 350F 25min. Cool 10. Refrigerate 2+ hrs.",
 [("baking","temp","350F","high","Document",0.9),("baking","duration","25 min","high","Document",0.9),("cooling","duration","10 min","high","Document",0.9),("refrigeration","minimum","2 hours","high","Document",0.9)]),
("Novel: 3mo draft, 6mo edit, 1yr agent, 1yr publish.",
 [("draft","duration","3 months"),("editing","duration","6 months"),("agent search","duration","1 year"),("publishing","duration","1 year")]),
("Pomodoro: 25min work, 5min break.",
 [("work session","duration","25 minutes"),("break","duration","5 minutes")]),
("Stock: $50 Jan, $120 Mar peak, $30 Apr crash, $65 now.",
 [("stock","January","$50"),("stock","March peak","$120"),("stock","April crash","$30"),("stock","current","$65")]),
("Learning: month 1 hell. Month 3 productive. Month 6 mentoring.",
 [("month_1","experience","very difficult"),("month_3","experience","productive"),("month_6","experience","mentoring others")]),
("Backup midnight. 45min duration. Replication lag spikes during.",
 [("backup","time","midnight"),("backup","duration","45 minutes"),("replication lag","spikes_during","backup window")]),
("Warranty: 1yr standard, 3yr premium, 5yr enterprise.",
 [("warranty","standard","1 year"),("warranty","premium","3 years"),("warranty","enterprise","5 years")]),
("Data retention: 90d hot, 1yr warm, 7yr cold (compliance).",
 [("retention","hot","90 days"),("retention","warm","1 year"),("retention","cold","7 years"),("cold","reason","compliance")]),
("Sprints 1-3 foundation. 4-6 core. 7-8 polish. 9 prep. 10 launch.",
 [("sprints 1-3","focus","foundation"),("sprints 4-6","focus","core features"),("sprints 7-8","focus","polish"),("sprint 9","focus","launch prep"),("sprint 10","focus","launch")]),
("Customer: signed Jan, onboarded Feb, ticket Mar, churned Jun.",
 [("customer","signed","January"),("customer","onboarded","February"),("customer","first_ticket","March"),("customer","churned","June")]),
("Interview: 30min phone, 2-4hr take-home, 4hr onsite, decision in 1wk.",
 [("phone screen","duration","30 min"),("take-home","duration","2-4 hours"),("onsite","duration","4 hours"),("decision","timeline","1 week")]),
("Competitor launched 6mo before us. 2x share but we grow faster.",
 [("competitor","launched","6 months before us"),("competitor","market_share","2x ours"),("our growth","vs_competitor","faster")]),
("Standup was 5min. Now 45min.",
 [("standup","initial","5 minutes"),("standup","now","45 minutes")]),
("Marketing: blog Mon. Design: graphics Wed. Realistic: Fri.",
 [("blog","marketing_wants","Monday"),("graphics","design_needs","Wednesday"),("realistic","estimate","Friday")]),
]
for text, triples in temporal_pairs:
    b7.append(D(text, mt(triples), "temporal"))
write_jsonl("decompose/batch7-temporal.jsonl", b7)

# ═══════════════════════════════════════════════════════════════
# For the remaining 6 batches, I'll create them with the same inline approach
# but keeping it more compact. Let me write them out.
# ═══════════════════════════════════════════════════════════════

print("\n=== DECOMPOSE BATCH 8: Relational ===")
exec(open(os.path.join(BASE, "gen_b8.py")).read())

print("\n=== DECOMPOSE BATCH 9: Technical Deep ===")
exec(open(os.path.join(BASE, "gen_b9.py")).read())

print("\n=== COMPOSE BATCH 4: Narrative ===")
exec(open(os.path.join(BASE, "gen_c4.py")).read())

print("\n=== COMPOSE BATCH 5: Conversational ===")
exec(open(os.path.join(BASE, "gen_c5.py")).read())

print("\n=== QUERY BATCH 4: Temporal ===")
exec(open(os.path.join(BASE, "gen_q4.py")).read())

print("\n=== QUERY BATCH 5: Reasoning ===")
exec(open(os.path.join(BASE, "gen_q5.py")).read())

print(f"\n{'='*50}")
print(f"Total new examples: {total}")

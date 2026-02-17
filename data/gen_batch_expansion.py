#!/usr/bin/env python3
"""Generate 8 new training data batches for Plasmon."""

import json
import os

def w(path, examples):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f:
        for ex in examples:
            f.write(json.dumps(ex, ensure_ascii=False) + '\n')
    print(f"  Wrote {len(examples)} examples to {path}")

BASE = os.path.expanduser("~/projects/valence-plasmon/data")

#####################################################################
# DECOMPOSE BATCH 6 — Edge Cases
#####################################################################
decompose6 = []

# Ambiguous statements
ambiguous = [
    ("I saw her duck", "(speaker, saw, her duck) [confidence:low, source:Conversation, weight_hint:0.5, note:ambiguous—could mean animal or action]"),
    ("The chicken is ready to eat", "(chicken, is_ready_for, eating) [confidence:medium, source:Conversation, weight_hint:0.6, note:ambiguous—chicken eating or being eaten]"),
    ("Visiting relatives can be boring", "(visiting relatives, can_be, boring) [confidence:medium, source:Conversation, weight_hint:0.6, note:ambiguous—visiting as activity or relatives who visit]"),
    ("They are cooking apples", "(they, are_cooking, apples) [confidence:medium, source:Conversation, weight_hint:0.6, note:ambiguous—cooking action or apple variety]"),
    ("The professor said the student was brilliant", "(professor, said, student was brilliant) [confidence:high, source:Conversation, weight_hint:0.8, note:attribution clear but sincerity unknown]"),
    ("Time flies like an arrow", "(time, flies_like, an arrow) [confidence:medium, source:Conversation, weight_hint:0.6, note:metaphorical/idiomatic expression]"),
    ("I need to go to the bank", "(speaker, needs_to_go_to, bank) [confidence:high, source:Conversation, weight_hint:0.7, note:ambiguous—financial institution or river bank]"),
    ("She told him that she would leave", "(she, told_him, she would leave) [confidence:high, source:Conversation, weight_hint:0.8, note:unclear timeline]"),
    ("The old man the boats", "(old [people], man, boats) [confidence:medium, source:Conversation, weight_hint:0.5, note:garden-path sentence]"),
    ("Buffalo buffalo Buffalo buffalo buffalo buffalo Buffalo buffalo", "(Buffalo_buffalo, buffalo, Buffalo_buffalo) [confidence:low, source:Conversation, weight_hint:0.3, note:grammatically valid but maximally ambiguous]"),
]

# Contradictions
contradictions = [
    ("The server is running fine. Actually wait, it's been down since 3am.", "(server, status, down) [confidence:high, source:Conversation, weight_hint:0.9, valid_from:3am]\n(server, previously_reported_as, running fine) [confidence:low, source:Conversation, weight_hint:0.2, note:corrected]"),
    ("We're using MySQL. No sorry, it's Postgres. We switched last month.", "(team, uses, Postgres) [confidence:high, source:Conversation, weight_hint:0.9]\n(team, previously_used, MySQL) [confidence:high, source:Conversation, weight_hint:0.8]\n(switch, happened, last month) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("Revenue was up 20%. Actually, that was Q2. Q3 was flat.", "(revenue, change_in_Q2, up 20%) [confidence:high, source:Conversation, weight_hint:0.85]\n(revenue, change_in_Q3, flat) [confidence:high, source:Conversation, weight_hint:0.9, note:corrected from initial claim]"),
    ("The feature ships Monday. Wait, PM just said it's pushed to Wednesday.", "(feature, ships_on, Wednesday) [confidence:high, source:Conversation, weight_hint:0.9, note:updated]\n(feature, previously_planned_for, Monday) [confidence:high, source:Conversation, weight_hint:0.7, note:superseded]"),
    ("John leads the backend team. Oh no, that's old info—Sarah took over.", "(Sarah, leads, backend team) [confidence:high, source:Conversation, weight_hint:0.9]\n(John, previously_led, backend team) [confidence:high, source:Conversation, weight_hint:0.7, note:outdated]"),
    ("Python 3.9 is the minimum. Hmm, actually we bumped it to 3.11 last sprint.", "(project, minimum_python_version, 3.11) [confidence:high, source:Conversation, weight_hint:0.9, note:corrected]\n(project, previous_minimum_python, 3.9) [confidence:high, source:Conversation, weight_hint:0.7, note:outdated]"),
    ("It's a monolith. Well, technically we started splitting out microservices but only auth is separate so far.", "(system, architecture, mostly monolith) [confidence:high, source:Conversation, weight_hint:0.85]\n(auth service, is_separate, true) [confidence:high, source:Conversation, weight_hint:0.9]\n(system, transitioning_to, microservices) [confidence:medium, source:Conversation, weight_hint:0.7]"),
    ("Costs are $5k/month. No wait, that was before we added the GPU instances. It's more like $12k now.", "(costs, current_amount, ~$12k/month) [confidence:high, source:Conversation, weight_hint:0.9, note:corrected]\n(costs, previous_amount, $5k/month) [confidence:high, source:Conversation, weight_hint:0.7, note:before GPU instances]\n(GPU instances, caused_increase_in, costs) [confidence:high, source:Conversation, weight_hint:0.85]"),
]

# Hedged claims
hedged = [
    ("I think the API might support batch requests, but I'm not 100% sure.", "(API, might_support, batch requests) [confidence:low, source:Conversation, weight_hint:0.4, note:speaker uncertain]"),
    ("Supposedly they're planning to deprecate v1 by end of year, but nobody's confirmed it.", "(v1 API, possibly_deprecated_by, end of year) [confidence:low, source:Conversation, weight_hint:0.3, note:unconfirmed rumor]"),
    ("The test coverage is probably around 60-70%, give or take.", "(test coverage, approximately, 60-70%) [confidence:medium, source:Conversation, weight_hint:0.6, note:estimate]"),
    ("It seems like React is their go-to for new projects, though some teams use Vue.", "(organization, primarily_uses, React) [confidence:medium, source:Conversation, weight_hint:0.7]\n(some teams, use, Vue) [confidence:medium, source:Conversation, weight_hint:0.6]"),
    ("From what I've heard, the outage was caused by a DNS misconfiguration, but don't quote me.", "(outage, possibly_caused_by, DNS misconfiguration) [confidence:low, source:Conversation, weight_hint:0.4, note:secondhand unconfirmed]"),
    ("Last I checked, the deployment takes about 20 minutes, but that might have changed.", "(deployment, duration, ~20 minutes) [confidence:medium, source:Conversation, weight_hint:0.5, note:potentially outdated]"),
    ("I believe they hired around 50 people last quarter? Somewhere in that range.", "(company, hired_approximately, 50 people) [confidence:medium, source:Conversation, weight_hint:0.5, note:approximate]\n(hiring, timeframe, last quarter) [confidence:medium, source:Conversation, weight_hint:0.6]"),
    ("It could be a memory leak or maybe a connection pool issue, hard to say without profiling.", "(issue, possible_cause, memory leak) [confidence:low, source:Conversation, weight_hint:0.4]\n(issue, possible_cause, connection pool issue) [confidence:low, source:Conversation, weight_hint:0.4]\n(diagnosis, requires, profiling) [confidence:medium, source:Conversation, weight_hint:0.7]"),
]

# Sarcasm
sarcasm = [
    ("Oh great, another meeting that could have been an email.", "(speaker, sentiment_toward, meeting) [confidence:high, source:Conversation, weight_hint:0.8, note:sarcastic—views meeting as unnecessary]\n(meeting, could_have_been, email) [confidence:high, source:Conversation, weight_hint:0.85, note:speaker's opinion]"),
    ("Sure, let's rewrite it in Rust. That'll only take six months.", "(suggestion, rewrite_in, Rust) [confidence:medium, source:Conversation, weight_hint:0.5, note:sarcastic—speaker skeptical]\n(rewrite, estimated_duration, six months) [confidence:medium, source:Conversation, weight_hint:0.6, note:likely sarcastic exaggeration]"),
    ("Yeah because what our codebase really needs is another framework.", "(speaker, opposes, adding another framework) [confidence:high, source:Conversation, weight_hint:0.85, note:sarcastic]"),
    ("Love how the CI pipeline only takes 45 minutes now. Real productivity booster.", "(CI pipeline, takes, 45 minutes) [confidence:high, source:Conversation, weight_hint:0.9]\n(speaker, views_as_too_slow, CI pipeline) [confidence:high, source:Conversation, weight_hint:0.85, note:sarcastic]"),
    ("Nothing says 'agile' like a 200-page requirements doc.", "(requirements doc, length, 200 pages) [confidence:medium, source:Conversation, weight_hint:0.7]\n(speaker, views_as_not_agile, process) [confidence:high, source:Conversation, weight_hint:0.85, note:sarcastic]"),
    ("Wow, only 47 dependencies for a todo app. Impressive.", "(todo app, has, 47 dependencies) [confidence:high, source:Conversation, weight_hint:0.8]\n(speaker, views_as_excessive, dependency count) [confidence:high, source:Conversation, weight_hint:0.85, note:sarcastic]"),
]

# Questions as statements
questions_as_statements = [
    ("Isn't Redis single-threaded?", "(Redis, is, single-threaded) [confidence:medium, source:Conversation, weight_hint:0.7, note:rhetorical question implying yes]"),
    ("Don't we already have a caching layer?", "(system, has, caching layer) [confidence:medium, source:Conversation, weight_hint:0.7, note:rhetorical—speaker believes yes]"),
    ("Wasn't the deadline supposed to be Friday?", "(deadline, was_supposed_to_be, Friday) [confidence:medium, source:Conversation, weight_hint:0.7, note:speaker believes deadline was Friday]"),
    ("Shouldn't we be using prepared statements for that?", "(recommendation, use, prepared statements) [confidence:high, source:Conversation, weight_hint:0.8, note:rhetorical suggestion]"),
    ("Didn't the team agree to use TypeScript for all new services?", "(team, agreed_to_use, TypeScript) [confidence:medium, source:Conversation, weight_hint:0.7, note:speaker believes this was agreed]\n(policy_scope, applies_to, all new services) [confidence:medium, source:Conversation, weight_hint:0.7]"),
    ("Isn't that endpoint already deprecated?", "(endpoint, status, possibly deprecated) [confidence:medium, source:Conversation, weight_hint:0.6, note:speaker implies yes]"),
    ("Aren't we over budget already?", "(project, status, possibly over budget) [confidence:medium, source:Conversation, weight_hint:0.6, note:speaker implies yes]"),
    ("Wasn't there a post-mortem about this exact issue last quarter?", "(similar issue, had_post_mortem, last quarter) [confidence:medium, source:Conversation, weight_hint:0.6, note:speaker recalls previous incident]"),
]

# Corrections with nuance
corrections = [
    ("Well actually, GraphQL doesn't replace REST—it's a different paradigm for different use cases.", "(GraphQL, does_not_replace, REST) [confidence:high, source:Conversation, weight_hint:0.85]\n(GraphQL, is_a, different paradigm) [confidence:high, source:Conversation, weight_hint:0.9]\n(GraphQL vs REST, depends_on, use case) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("That's not quite right. Kubernetes doesn't do service mesh by default—you need Istio or Linkerd for that.", "(Kubernetes, does_not_include_by_default, service mesh) [confidence:high, source:Conversation, weight_hint:0.9]\n(Istio, provides, service mesh for Kubernetes) [confidence:high, source:Conversation, weight_hint:0.85]\n(Linkerd, provides, service mesh for Kubernetes) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("Close, but Docker isn't a VM. It uses containerization, which shares the host kernel.", "(Docker, is_not_a, VM) [confidence:high, source:Conversation, weight_hint:0.9]\n(Docker, uses, containerization) [confidence:high, source:Conversation, weight_hint:0.95]\n(containerization, shares, host kernel) [confidence:high, source:Conversation, weight_hint:0.9]"),
    ("Hmm not exactly. OAuth2 is authorization, not authentication. OIDC adds the auth layer on top.", "(OAuth2, is_for, authorization) [confidence:high, source:Conversation, weight_hint:0.9]\n(OAuth2, is_not_for, authentication) [confidence:high, source:Conversation, weight_hint:0.9]\n(OIDC, adds, authentication layer) [confidence:high, source:Conversation, weight_hint:0.9]\n(OIDC, built_on, OAuth2) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("NoSQL isn't schemaless, that's a myth. It's schema-on-read versus schema-on-write.", "(NoSQL, is_not, truly schemaless) [confidence:high, source:Conversation, weight_hint:0.85, note:common misconception]\n(NoSQL, uses, schema-on-read) [confidence:high, source:Conversation, weight_hint:0.85]\n(SQL, uses, schema-on-write) [confidence:high, source:Conversation, weight_hint:0.85]"),
]

# Mixed messy inputs
messy = [
    ("tbh the api is kinda broken rn, returns 500s randomly. prod only tho, staging works fine", "(API, has_issue, random 500 errors) [confidence:high, source:Conversation, weight_hint:0.85]\n(issue, affects, production only) [confidence:high, source:Conversation, weight_hint:0.85]\n(staging, status, working) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("lol we shipped without tests again 🙃 jake says it's fine bc it's just a hotfix", "(team, shipped_without, tests) [confidence:high, source:Conversation, weight_hint:0.85]\n(jake, says, it's fine) [confidence:medium, source:Conversation, weight_hint:0.6]\n(justification, reason, it's a hotfix) [confidence:medium, source:Conversation, weight_hint:0.6]"),
    ("so like... the db is 95% full? and nobody set up alerts?? cool cool cool", "(database, capacity_used, ~95%) [confidence:high, source:Conversation, weight_hint:0.85]\n(alerts, status, not configured) [confidence:high, source:Conversation, weight_hint:0.8]\n(speaker, sentiment, frustrated) [confidence:high, source:Conversation, weight_hint:0.8]"),
    ("idk if this is related but the memory usage spiked right after we deployed the new cron job", "(memory usage, spiked, after deployment) [confidence:high, source:Observation, weight_hint:0.85]\n(new cron job, possibly_caused, memory spike) [confidence:medium, source:Conversation, weight_hint:0.6, note:correlation not confirmed as causation]"),
    ("@channel URGENT: payments broken. stripe webhook returning 401. someone pls look ASAP", "(payments, status, broken) [confidence:high, source:Conversation, weight_hint:0.95, note:urgent]\n(Stripe webhook, returning, 401) [confidence:high, source:Conversation, weight_hint:0.95]\n(issue, priority, urgent/ASAP) [confidence:high, source:Conversation, weight_hint:0.95]"),
    ("K so prod DB is on 14.2, staging is 15.1, dev is 16.0. Yes this is as bad as it sounds.", "(production DB, version, PostgreSQL 14.2) [confidence:high, source:Conversation, weight_hint:0.9]\n(staging DB, version, PostgreSQL 15.1) [confidence:high, source:Conversation, weight_hint:0.9]\n(dev DB, version, PostgreSQL 16.0) [confidence:high, source:Conversation, weight_hint:0.9]\n(version inconsistency, assessed_as, problematic) [confidence:high, source:Conversation, weight_hint:0.8]"),
    ("nvm figured it out. was a CORS thing. added the header and it works now 🎉", "(issue, was_caused_by, CORS) [confidence:high, source:Conversation, weight_hint:0.9]\n(fix, involved, adding CORS header) [confidence:high, source:Conversation, weight_hint:0.9]\n(issue, status, resolved) [confidence:high, source:Conversation, weight_hint:0.95]"),
    ("can someone remind me—do we use semantic versioning or date-based? I keep forgetting", "(team, versioning_scheme, unknown to speaker) [confidence:low, source:Conversation, weight_hint:0.3]\n(speaker, asking_about, versioning scheme) [confidence:high, source:Conversation, weight_hint:0.9]"),
]

# Empty / minimal / edge
edge_minimal = [
    (".", "No extractable triples. [note:input too minimal]"),
    ("👍", "No extractable triples. [note:emoji-only input, likely acknowledgment]"),
    ("", "No extractable triples. [note:empty input]"),
    ("???", "No extractable triples. [note:unclear input, possibly expressing confusion]"),
    ("same", "No extractable triples. [note:agreement with previous context, no standalone meaning]"),
    ("The the the", "No extractable triples. [note:malformed input]"),
    ("TBD", "(something, status, to be determined) [confidence:low, source:Conversation, weight_hint:0.3, note:no context for what is TBD]"),
    ("Yes and no.", "No extractable triples. [note:ambivalent response without context]"),
    ("It depends.", "No extractable triples. [note:conditional response without context]"),
    ("LGTM ship it", "(something, approval_status, approved) [confidence:high, source:Conversation, weight_hint:0.85, note:no context for what was approved]"),
]

# Double negatives and complex logic
complex_logic = [
    ("It's not that the system can't handle the load, it's that it shouldn't have to.", "(system, can_handle, the load) [confidence:high, source:Conversation, weight_hint:0.85]\n(speaker, believes, system should not need to handle the load) [confidence:high, source:Conversation, weight_hint:0.85, note:architectural concern]"),
    ("Nobody doesn't like the new UI. Well, except maybe Dave.", "(new UI, generally_liked_by, team) [confidence:high, source:Conversation, weight_hint:0.8, note:double negative = positive]\n(Dave, might_not_like, new UI) [confidence:medium, source:Conversation, weight_hint:0.6]"),
    ("Unless I'm mistaken, the contract requires 99.9% uptime, not 99.99%.", "(contract, requires, 99.9% uptime) [confidence:medium, source:Conversation, weight_hint:0.75, note:speaker hedging]\n(contract, does_not_require, 99.99% uptime) [confidence:medium, source:Conversation, weight_hint:0.7]"),
    ("We can neither confirm nor deny that the feature is in development.", "(feature, development_status, undisclosed) [confidence:high, source:Conversation, weight_hint:0.7, note:deliberately evasive response]"),
    ("I wouldn't say it's not working, but I also wouldn't say it's working well.", "(system, status, partially functional) [confidence:medium, source:Conversation, weight_hint:0.6, note:hedged double negative—working but poorly]"),
    ("Every time we don't do a code review, something breaks. Without exception.", "(skipping code review, causes, breakage) [confidence:high, source:Conversation, weight_hint:0.9]\n(code review, prevents, breakage) [confidence:high, source:Conversation, weight_hint:0.9, note:stated as universal rule]"),
]

# Multi-speaker
multi_speaker = [
    ("Alice: The deploy is at 3pm. Bob: I thought it was 4pm? Alice: Changed it this morning.", "(deploy, scheduled_for, 3pm) [confidence:high, source:Conversation, weight_hint:0.9, note:Alice confirmed]\n(deploy, previously_scheduled_for, 4pm) [confidence:high, source:Conversation, weight_hint:0.7, note:Bob's outdated info]\n(schedule_change, happened, this morning) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("PM: We need this by Friday. Dev: That's not realistic. PM: What about next Wednesday? Dev: Doable.", "(feature, deadline_proposed, Friday) [confidence:low, source:Conversation, weight_hint:0.3, note:rejected as unrealistic]\n(feature, deadline_agreed, next Wednesday) [confidence:high, source:Conversation, weight_hint:0.85]\n(dev team, assessed_friday_as, not realistic) [confidence:high, source:Conversation, weight_hint:0.8]"),
    ("CTO: We're going all-in on AWS. VP Eng: What about our GCP contracts? CTO: We'll let those expire.", "(company, strategy, all-in on AWS) [confidence:high, source:Conversation, weight_hint:0.9, note:CTO decision]\n(company, has, existing GCP contracts) [confidence:high, source:Conversation, weight_hint:0.85]\n(GCP contracts, plan, let expire) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("Q: Does the API support pagination? A: Yes, cursor-based. Q: What about offset? A: We removed offset in v3.", "(API, supports, cursor-based pagination) [confidence:high, source:Conversation, weight_hint:0.9]\n(API v3, removed, offset pagination) [confidence:high, source:Conversation, weight_hint:0.9]\n(API, previously_supported, offset pagination) [confidence:high, source:Conversation, weight_hint:0.8]"),
]

# Conditional statements
conditionals = [
    ("If the cache hit rate drops below 80%, we should scale up Redis.", "(cache hit rate, threshold, 80%) [confidence:high, source:Conversation, weight_hint:0.85]\n(action_if_below_threshold, scale_up, Redis) [confidence:high, source:Conversation, weight_hint:0.85, note:conditional recommendation]"),
    ("We'll migrate to arm64 assuming the benchmarks look good.", "(migration, target, arm64) [confidence:medium, source:Conversation, weight_hint:0.7, note:conditional on benchmarks]\n(migration, condition, benchmarks look good) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("As long as we keep the API backwards-compatible, breaking changes in the internals are fine.", "(API, must_be, backwards-compatible) [confidence:high, source:Conversation, weight_hint:0.9]\n(internal breaking changes, allowed_if, API backwards-compatible) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("Either we fix the N+1 queries or we add more read replicas. Can't do neither.", "(option_1, fix, N+1 queries) [confidence:high, source:Conversation, weight_hint:0.85]\n(option_2, add, more read replicas) [confidence:high, source:Conversation, weight_hint:0.85]\n(one option, must_be, chosen) [confidence:high, source:Conversation, weight_hint:0.9]"),
]

# Combine all into batch6
for text, output in ambiguous:
    decompose6.append({"input": f"[DECOMPOSE] {text}", "output": output, "format": "edge-case", "source_article": "synthetic"})
for text, output in contradictions:
    decompose6.append({"input": f"[DECOMPOSE] {text}", "output": output, "format": "correction", "source_article": "synthetic"})
for text, output in hedged:
    decompose6.append({"input": f"[DECOMPOSE] {text}", "output": output, "format": "hedged", "source_article": "synthetic"})
for text, output in sarcasm:
    decompose6.append({"input": f"[DECOMPOSE] {text}", "output": output, "format": "sarcasm", "source_article": "synthetic"})
for text, output in questions_as_statements:
    decompose6.append({"input": f"[DECOMPOSE] {text}", "output": output, "format": "rhetorical", "source_article": "synthetic"})
for text, output in corrections:
    decompose6.append({"input": f"[DECOMPOSE] {text}", "output": output, "format": "correction", "source_article": "synthetic"})
for text, output in messy:
    decompose6.append({"input": f"[DECOMPOSE] {text}", "output": output, "format": "messy", "source_article": "synthetic"})
for text, output in edge_minimal:
    decompose6.append({"input": f"[DECOMPOSE] {text}", "output": output, "format": "edge-case", "source_article": "synthetic"})
for text, output in complex_logic:
    decompose6.append({"input": f"[DECOMPOSE] {text}", "output": output, "format": "complex-logic", "source_article": "synthetic"})
for text, output in multi_speaker:
    decompose6.append({"input": f"[DECOMPOSE] {text}", "output": output, "format": "multi-speaker", "source_article": "synthetic"})
for text, output in conditionals:
    decompose6.append({"input": f"[DECOMPOSE] {text}", "output": output, "format": "conditional", "source_article": "synthetic"})

# Pad to ~200 with more varied examples
more_edge = [
    ("I mean, it works, but 'works' is doing a lot of heavy lifting there.",
     "(system, status, technically functional) [confidence:medium, source:Conversation, weight_hint:0.6, note:speaker implies barely working]"),
    ("The documentation says X but the code does Y.",
     "(documentation, says, X) [confidence:high, source:Document, weight_hint:0.7]\n(code, does, Y) [confidence:high, source:Observation, weight_hint:0.9]\n(documentation, contradicts, code behavior) [confidence:high, source:Inference, weight_hint:0.85]"),
    ("According to the logs it never happened, but three customers reported it.",
     "(event, not_in, logs) [confidence:high, source:Observation, weight_hint:0.85]\n(event, reported_by, three customers) [confidence:high, source:Observation, weight_hint:0.9]\n(logs, possibly_incomplete, true) [confidence:medium, source:Inference, weight_hint:0.7]"),
    ("It's not a bug, it's a feature. No seriously, the PM requested it.",
     "(behavior, is_a, intended feature) [confidence:high, source:Conversation, weight_hint:0.85]\n(PM, requested, this behavior) [confidence:high, source:Conversation, weight_hint:0.9]"),
    ("We should probably maybe possibly consider looking into that at some point.",
     "(speaker, suggests, investigating something) [confidence:low, source:Conversation, weight_hint:0.2, note:extremely hedged, low commitment]"),
    ("50% of the time it works every time",
     "(system, reliability, ~50%) [confidence:medium, source:Conversation, weight_hint:0.6, note:humorous/contradictory phrasing]"),
    ("The intern fixed the production database. Yes, the intern. Yes, production.",
     "(intern, fixed, production database) [confidence:high, source:Conversation, weight_hint:0.9]\n(speaker, surprised_by, intern accessing production) [confidence:high, source:Conversation, weight_hint:0.8]"),
    ("Everything is fine. 🔥🔥🔥",
     "(situation, status, not fine) [confidence:high, source:Conversation, weight_hint:0.85, note:sarcastic—emojis contradict text]"),
    ("We need it yesterday.",
     "(deliverable, urgency, extremely urgent) [confidence:high, source:Conversation, weight_hint:0.9, note:idiomatic—means already overdue]"),
    ("Works on my machine ¯\\_(ツ)_/¯",
     "(issue, reproducible_on, reporter's machine only/not reporter's machine) [confidence:medium, source:Conversation, weight_hint:0.6]\n(speaker, cannot_reproduce, issue locally) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("That's technically correct—the best kind of correct.",
     "(statement, is, technically correct) [confidence:high, source:Conversation, weight_hint:0.85]\n(speaker, implies, correctness is narrow/pedantic) [confidence:high, source:Conversation, weight_hint:0.7, note:humorous reference]"),
    ("The system handles 10k requests per second. In theory.",
     "(system, theoretical_throughput, 10k req/s) [confidence:medium, source:Conversation, weight_hint:0.6, note:theoretical, not proven in practice]"),
    ("Let's just add another layer of abstraction, that always helps (it doesn't).",
     "(speaker, opposes, adding abstraction layer) [confidence:high, source:Conversation, weight_hint:0.85, note:sarcastic parenthetical clarifies]"),
    ("Sure, 'temporary' fix. It's been in prod for 3 years.",
     "(fix, labeled_as, temporary) [confidence:high, source:Conversation, weight_hint:0.7]\n(fix, in_production_for, 3 years) [confidence:high, source:Conversation, weight_hint:0.9]\n(fix, effectively, permanent) [confidence:high, source:Conversation, weight_hint:0.85, note:sarcastic]"),
    ("I neither endorse nor condemn this architectural choice. I simply observe.",
     "(speaker, stance_on, architectural choice) [confidence:low, source:Conversation, weight_hint:0.3, note:deliberately neutral/evasive]"),
    ("Did anyone actually test this or did we just... hope?",
     "(testing, possibly_not_done, true) [confidence:medium, source:Conversation, weight_hint:0.7, note:rhetorical question implies no testing]"),
    ("The query is fast! *for a query that touches every table in the database*",
     "(query, described_as, fast) [confidence:low, source:Conversation, weight_hint:0.4, note:qualified—touches every table]\n(query, touches, every table) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("In the immortal words of the on-call engineer at 3am: 'why'",
     "(on-call engineer, expressed, frustration at 3am) [confidence:high, source:Conversation, weight_hint:0.7, note:anecdotal/humorous]"),
    ("Both options are terrible but option B is slightly less terrible.",
     "(option_A, quality, terrible) [confidence:high, source:Conversation, weight_hint:0.8]\n(option_B, quality, slightly less terrible) [confidence:high, source:Conversation, weight_hint:0.8]\n(speaker, prefers, option B) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("Requirements: make it fast, make it secure, make it cheap. Pick one.",
     "(requirements, include, fast) [confidence:high, source:Conversation, weight_hint:0.85]\n(requirements, include, secure) [confidence:high, source:Conversation, weight_hint:0.85]\n(requirements, include, cheap) [confidence:high, source:Conversation, weight_hint:0.85]\n(speaker, believes, all three are mutually exclusive) [confidence:high, source:Conversation, weight_hint:0.8]"),
    ("Per the spec, null means 'unknown'. Per the code, null means 'crash'.",
     "(spec, defines_null_as, unknown) [confidence:high, source:Document, weight_hint:0.85]\n(code, treats_null_as, crash trigger) [confidence:high, source:Observation, weight_hint:0.9]\n(null handling, has, spec vs implementation mismatch) [confidence:high, source:Inference, weight_hint:0.9]"),
    ("I have no strong feelings one way or the other. Just kidding, I have MANY strong feelings.",
     "(speaker, has_strong_opinions_about, topic) [confidence:high, source:Conversation, weight_hint:0.85, note:initial denial was sarcastic]"),
    ("The feature is done. Pending QA. And design review. And security audit. And PM sign-off. So basically not done.",
     "(feature, development_status, code complete) [confidence:high, source:Conversation, weight_hint:0.85]\n(feature, pending, QA) [confidence:high, source:Conversation, weight_hint:0.85]\n(feature, pending, design review) [confidence:high, source:Conversation, weight_hint:0.85]\n(feature, pending, security audit) [confidence:high, source:Conversation, weight_hint:0.85]\n(feature, pending, PM sign-off) [confidence:high, source:Conversation, weight_hint:0.85]\n(feature, effectively, not done) [confidence:high, source:Conversation, weight_hint:0.9]"),
    ("We removed the feature nobody used. Now everyone's asking for it.",
     "(feature, was_removed, due to low usage) [confidence:high, source:Conversation, weight_hint:0.85]\n(feature, now_requested_by, many users) [confidence:high, source:Conversation, weight_hint:0.85, note:ironic outcome]"),
    ("The monitoring shows everything green. The users say everything's broken. Both are correct.",
     "(monitoring, shows, all green) [confidence:high, source:Observation, weight_hint:0.85]\n(users, report, everything broken) [confidence:high, source:Observation, weight_hint:0.85]\n(monitoring, inadequate_for, detecting user-facing issues) [confidence:high, source:Inference, weight_hint:0.8]"),
    ("Allegedly the system supports 10 million users. Allegedly.",
     "(system, claimed_to_support, 10 million users) [confidence:low, source:Conversation, weight_hint:0.4, note:speaker clearly skeptical—repeated 'allegedly']"),
]
for text, output in more_edge:
    decompose6.append({"input": f"[DECOMPOSE] {text}", "output": output, "format": "edge-case", "source_article": "synthetic"})

# More padding to reach ~200
additional_edge = [
    ("The API returns 200 OK but the body says {\"error\": true}. Make it make sense.",
     "(API, returns, HTTP 200 OK) [confidence:high, source:Observation, weight_hint:0.9]\n(response body, contains, error flag true) [confidence:high, source:Observation, weight_hint:0.9]\n(API, has, misleading status codes) [confidence:high, source:Inference, weight_hint:0.85]"),
    ("We're agile now! *sends 47-page sprint planning document*",
     "(team, claims_to_be, agile) [confidence:high, source:Conversation, weight_hint:0.7]\n(sprint planning document, length, 47 pages) [confidence:high, source:Conversation, weight_hint:0.8]\n(speaker, implies, team is not truly agile) [confidence:high, source:Conversation, weight_hint:0.85, note:sarcastic]"),
    ("It's a microservice. It has 2 million lines of code. Micro.",
     "(service, classified_as, microservice) [confidence:medium, source:Conversation, weight_hint:0.5, note:speaker disputes classification]\n(service, lines_of_code, 2 million) [confidence:high, source:Conversation, weight_hint:0.85]\n(speaker, views_as, not actually micro) [confidence:high, source:Conversation, weight_hint:0.85, note:sarcastic]"),
    ("Dropped tables in prod. It was test data though! ...mostly.",
     "(tables, dropped_in, production) [confidence:high, source:Conversation, weight_hint:0.95]\n(data, claimed_to_be, test data) [confidence:medium, source:Conversation, weight_hint:0.6, note:'mostly' implies some real data affected]"),
    ("The fix is simple—we just need to refactor the entire authentication system. Simple!",
     "(fix, requires, refactoring entire auth system) [confidence:high, source:Conversation, weight_hint:0.9]\n(speaker, sarcastically_describes_as, simple) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("JIRA says the ticket is 'In Progress'. It's been 'In Progress' for 6 months.",
     "(ticket, JIRA_status, In Progress) [confidence:high, source:Observation, weight_hint:0.85]\n(ticket, in_status_for, 6 months) [confidence:high, source:Conversation, weight_hint:0.85]\n(ticket, effectively, stalled) [confidence:high, source:Inference, weight_hint:0.85]"),
    ("I would explain the architecture but I'd need a PhD in archaeology first.",
     "(architecture, complexity, very high) [confidence:high, source:Conversation, weight_hint:0.8, note:humorous exaggeration]\n(architecture, described_as, legacy/ancient) [confidence:high, source:Conversation, weight_hint:0.8]"),
    ("Zero downtime deployment they said. Fun for the whole family they said.",
     "(zero downtime deployment, attempted, true) [confidence:high, source:Conversation, weight_hint:0.8]\n(zero downtime deployment, succeeded, likely not) [confidence:high, source:Conversation, weight_hint:0.8, note:sarcastic implies failure]"),
    ("Not sure if it's a race condition or if the universe just hates us.",
     "(issue, possible_cause, race condition) [confidence:medium, source:Conversation, weight_hint:0.7]\n(issue, difficult_to_diagnose, true) [confidence:high, source:Conversation, weight_hint:0.8, note:humorous frustration]"),
    ("I guess technically it's not a memory leak if you never free any memory. *taps forehead*",
     "(system, never_frees, memory) [confidence:high, source:Conversation, weight_hint:0.85]\n(system, has, memory management issue) [confidence:high, source:Inference, weight_hint:0.9, note:humorous but real problem]"),
    ("Half the team thinks we should use Kafka and the other half has actually used Kafka.",
     "(half of team, supports, Kafka) [confidence:high, source:Conversation, weight_hint:0.8]\n(other half, opposes, Kafka) [confidence:high, source:Conversation, weight_hint:0.8]\n(Kafka experience, correlates_with, opposing Kafka) [confidence:high, source:Conversation, weight_hint:0.85, note:implies Kafka is difficult in practice]"),
    ("Don't worry about backwards compatibility, nobody uses v1. *looks at analytics* Oh. Oh no.",
     "(v1, initially_thought, unused) [confidence:low, source:Conversation, weight_hint:0.3, note:immediately disproven]\n(v1, actually, has significant usage) [confidence:high, source:Observation, weight_hint:0.9]\n(backwards compatibility, is, important) [confidence:high, source:Inference, weight_hint:0.9]"),
    ("Senior engineer: 'this should take 2 hours'. Three weeks later...",
     "(task, estimated_at, 2 hours) [confidence:high, source:Conversation, weight_hint:0.7]\n(task, actually_took, 3+ weeks) [confidence:high, source:Conversation, weight_hint:0.85]\n(estimate, was, severely underestimated) [confidence:high, source:Inference, weight_hint:0.9]"),
    ("Rollback plan: hope. Backup plan: pray.",
     "(rollback plan, status, nonexistent) [confidence:high, source:Conversation, weight_hint:0.85, note:humorous but concerning]\n(backup plan, status, nonexistent) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("We call it 'eventual consistency' but honestly it's more like 'eventual'.",
     "(system, uses, eventual consistency) [confidence:high, source:Conversation, weight_hint:0.7]\n(consistency, achieved, very slowly/questionably) [confidence:high, source:Conversation, weight_hint:0.8, note:humorous critique]"),
    ("The cluster is self-healing! *heals itself by crashing and restarting*",
     "(cluster, described_as, self-healing) [confidence:high, source:Conversation, weight_hint:0.7]\n(self-healing mechanism, is_actually, crash and restart) [confidence:high, source:Conversation, weight_hint:0.85, note:speaker implies this is inadequate]"),
    ("In conclusion, everything is on fire but in a controlled way. Mostly controlled. Mostly.",
     "(situation, status, problematic) [confidence:high, source:Conversation, weight_hint:0.85]\n(situation, partially_under_control, true) [confidence:medium, source:Conversation, weight_hint:0.6, note:speaker uncertain about degree of control]"),
    ("No comments in the code. But that's fine because the variable names are things like x1, x2, tmp3, and asdf.",
     "(code, has_no, comments) [confidence:high, source:Observation, weight_hint:0.9]\n(code, has, poor variable names) [confidence:high, source:Observation, weight_hint:0.9]\n(code, readability, very low) [confidence:high, source:Inference, weight_hint:0.9]"),
    ("The CEO said AI will solve all our problems. The CTO said nothing and poured more coffee.",
     "(CEO, believes, AI will solve all problems) [confidence:high, source:Conversation, weight_hint:0.7]\n(CTO, sentiment, skeptical/resigned) [confidence:high, source:Conversation, weight_hint:0.8, note:inferred from reaction]"),
    ("I love how the error message just says 'Something went wrong'. Very helpful. 10/10.",
     "(error message, content, 'Something went wrong') [confidence:high, source:Observation, weight_hint:0.9]\n(error message, helpfulness, very low) [confidence:high, source:Conversation, weight_hint:0.9, note:sarcastic]"),
]
for text, output in additional_edge:
    decompose6.append({"input": f"[DECOMPOSE] {text}", "output": output, "format": "edge-case", "source_article": "synthetic"})

w(f"{BASE}/decompose/batch6-edge-cases.jsonl", decompose6)

#####################################################################
# DECOMPOSE BATCH 7 — Temporal
#####################################################################
decompose7 = []

temporal_examples = [
    # Schedules
    ("Sprint planning is Monday at 10am, daily standup at 9:15, retro Friday at 3pm.",
     "(sprint planning, scheduled_for, Monday 10am) [confidence:high, source:Conversation, weight_hint:0.9]\n(daily standup, scheduled_for, 9:15am daily) [confidence:high, source:Conversation, weight_hint:0.9]\n(retro, scheduled_for, Friday 3pm) [confidence:high, source:Conversation, weight_hint:0.9]"),
    ("Deploy window is Tuesday and Thursday 2-4pm PST. No deploys on Fridays.",
     "(deploy window, days, Tuesday and Thursday) [confidence:high, source:Conversation, weight_hint:0.9]\n(deploy window, time, 2-4pm PST) [confidence:high, source:Conversation, weight_hint:0.9]\n(Friday deploys, policy, not allowed) [confidence:high, source:Conversation, weight_hint:0.95]"),
    ("Board meeting quarterly—next one is March 15. Prep starts two weeks before.",
     "(board meeting, frequency, quarterly) [confidence:high, source:Conversation, weight_hint:0.9]\n(next board meeting, date, March 15) [confidence:high, source:Conversation, weight_hint:0.9]\n(board meeting prep, starts, two weeks before meeting) [confidence:high, source:Conversation, weight_hint:0.85]"),
    
    # Deadlines
    ("MVP due March 1. Beta by April 15. GA targeting June.",
     "(MVP, deadline, March 1) [confidence:high, source:Conversation, weight_hint:0.9]\n(Beta, deadline, April 15) [confidence:high, source:Conversation, weight_hint:0.9]\n(GA, target, June) [confidence:medium, source:Conversation, weight_hint:0.8, note:'targeting' implies less firm]"),
    ("Contract renewal is September 30. Need to decide by August 15 at the latest.",
     "(contract renewal, date, September 30) [confidence:high, source:Conversation, weight_hint:0.9]\n(decision deadline, date, August 15) [confidence:high, source:Conversation, weight_hint:0.9]"),
    ("SOC 2 audit is in 6 weeks. We're nowhere near ready.",
     "(SOC 2 audit, timeframe, 6 weeks from now) [confidence:high, source:Conversation, weight_hint:0.9]\n(audit readiness, status, not ready) [confidence:high, source:Conversation, weight_hint:0.9]"),
    
    # Historical sequences
    ("The company started with PHP in 2015, moved to Node in 2018, and we're migrating to Go now.",
     "(company, used, PHP) [confidence:high, source:Conversation, weight_hint:0.85, valid_from:2015, valid_until:2018]\n(company, used, Node.js) [confidence:high, source:Conversation, weight_hint:0.85, valid_from:2018]\n(company, migrating_to, Go) [confidence:high, source:Conversation, weight_hint:0.9, valid_from:now]"),
    ("v1 launched 2019. v2 was a ground-up rewrite in 2021. v3 is incremental, started last quarter.",
     "(v1, launched, 2019) [confidence:high, source:Conversation, weight_hint:0.9]\n(v2, launched, 2021) [confidence:high, source:Conversation, weight_hint:0.9]\n(v2, was_a, ground-up rewrite) [confidence:high, source:Conversation, weight_hint:0.9]\n(v3, type, incremental update) [confidence:high, source:Conversation, weight_hint:0.85]\n(v3, started, last quarter) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("First we tried Heroku, then ECS, now we're on Kubernetes. Each migration took about 6 months.",
     "(team, used, Heroku) [confidence:high, source:Conversation, weight_hint:0.8, note:first platform]\n(team, used, ECS) [confidence:high, source:Conversation, weight_hint:0.8, note:second platform]\n(team, currently_uses, Kubernetes) [confidence:high, source:Conversation, weight_hint:0.9]\n(each migration, duration, ~6 months) [confidence:high, source:Conversation, weight_hint:0.85]"),
    
    # Used to / now
    ("We used to deploy manually but now everything goes through the CI/CD pipeline.",
     "(deployment, method, CI/CD pipeline) [confidence:high, source:Conversation, weight_hint:0.9, valid_from:current]\n(deployment, previous_method, manual) [confidence:high, source:Conversation, weight_hint:0.8, note:historical]"),
    ("The team was 5 people when I joined. Now we're 30. Growth has been insane.",
     "(team size, was, 5) [confidence:high, source:Conversation, weight_hint:0.8, note:when speaker joined]\n(team size, is, 30) [confidence:high, source:Conversation, weight_hint:0.9, valid_from:current]\n(team, growth, significant) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("Latency was 500ms average last year. After the optimization push it's down to 50ms.",
     "(latency, was, 500ms average) [confidence:high, source:Conversation, weight_hint:0.8, valid_until:optimization]\n(latency, is, 50ms) [confidence:high, source:Conversation, weight_hint:0.9, valid_from:after optimization]\n(optimization push, improved_latency_by, 10x) [confidence:high, source:Inference, weight_hint:0.9]"),
    ("Tests used to take 2 hours. We parallelized them and now they're 15 minutes.",
     "(test suite, duration, 2 hours) [confidence:high, source:Conversation, weight_hint:0.8, note:before parallelization]\n(test suite, duration, 15 minutes) [confidence:high, source:Conversation, weight_hint:0.9, valid_from:after parallelization]\n(parallelization, reduced_test_time, from 2h to 15m) [confidence:high, source:Conversation, weight_hint:0.9]"),
    ("Auth was handled by a third-party service until they raised prices 300%. Now it's in-house.",
     "(auth, was_handled_by, third-party service) [confidence:high, source:Conversation, weight_hint:0.85, note:historical]\n(third-party, raised_prices, 300%) [confidence:high, source:Conversation, weight_hint:0.85]\n(auth, now_handled, in-house) [confidence:high, source:Conversation, weight_hint:0.9]"),
    
    # Version changes
    ("React 18 introduced concurrent rendering. We're still on 17 but planning to upgrade next quarter.",
     "(React 18, introduced, concurrent rendering) [confidence:high, source:Conversation, weight_hint:0.9]\n(team, current_react_version, 17) [confidence:high, source:Conversation, weight_hint:0.9]\n(React upgrade, planned_for, next quarter) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("Python 3.12 broke our linting setup because they changed the AST module. Took a week to fix.",
     "(Python 3.12, broke, linting setup) [confidence:high, source:Conversation, weight_hint:0.9]\n(breakage, caused_by, AST module changes) [confidence:high, source:Conversation, weight_hint:0.9]\n(fix, duration, one week) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("We pinned Node to 18 LTS. 20 is out but we're waiting for the ecosystem to catch up.",
     "(project, node_version, 18 LTS) [confidence:high, source:Conversation, weight_hint:0.9]\n(Node 20, status, available but not adopted) [confidence:high, source:Conversation, weight_hint:0.85]\n(upgrade_blocked_by, ecosystem compatibility) [confidence:high, source:Conversation, weight_hint:0.85]"),
    
    # Duration / frequency
    ("The incident lasted 4 hours. Root cause analysis took another 2 days.",
     "(incident, duration, 4 hours) [confidence:high, source:Conversation, weight_hint:0.9]\n(root cause analysis, duration, 2 days) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("We do releases every two weeks. Hotfixes can go out anytime with PM approval.",
     "(releases, frequency, every two weeks) [confidence:high, source:Conversation, weight_hint:0.9]\n(hotfixes, frequency, as needed) [confidence:high, source:Conversation, weight_hint:0.85]\n(hotfixes, require, PM approval) [confidence:high, source:Conversation, weight_hint:0.9]"),
    ("Cache TTL is 5 minutes for user data, 1 hour for config, 24 hours for static assets.",
     "(cache TTL, user_data, 5 minutes) [confidence:high, source:Conversation, weight_hint:0.9]\n(cache TTL, config, 1 hour) [confidence:high, source:Conversation, weight_hint:0.9]\n(cache TTL, static_assets, 24 hours) [confidence:high, source:Conversation, weight_hint:0.9]"),
    ("DB backups run nightly at 2am UTC. Retention is 30 days. Weekly snapshots kept for a year.",
     "(DB backups, frequency, nightly at 2am UTC) [confidence:high, source:Conversation, weight_hint:0.9]\n(backup retention, daily, 30 days) [confidence:high, source:Conversation, weight_hint:0.9]\n(backup retention, weekly_snapshots, 1 year) [confidence:high, source:Conversation, weight_hint:0.9]"),
    
    # Complex temporal reasoning
    ("The feature was specced in January, development started in March due to the reorg, and it shipped in July—3 months late.",
     "(feature, specced_in, January) [confidence:high, source:Conversation, weight_hint:0.85]\n(development, started_in, March) [confidence:high, source:Conversation, weight_hint:0.9]\n(development delay, caused_by, reorg) [confidence:high, source:Conversation, weight_hint:0.85]\n(feature, shipped_in, July) [confidence:high, source:Conversation, weight_hint:0.9]\n(feature, was, 3 months late) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("Black Friday traffic peaks from 6am-2pm EST. We pre-scale at 4am and keep extra capacity until midnight.",
     "(Black Friday traffic, peaks, 6am-2pm EST) [confidence:high, source:Conversation, weight_hint:0.9]\n(pre-scaling, starts_at, 4am EST) [confidence:high, source:Conversation, weight_hint:0.9]\n(extra capacity, maintained_until, midnight) [confidence:high, source:Conversation, weight_hint:0.9]"),
    ("The SLA guarantees 99.9% uptime measured monthly. We've hit 99.95% for the last 6 months straight.",
     "(SLA, guarantees, 99.9% uptime) [confidence:high, source:Conversation, weight_hint:0.9]\n(SLA, measured, monthly) [confidence:high, source:Conversation, weight_hint:0.9]\n(actual uptime, last_6_months, 99.95%) [confidence:high, source:Conversation, weight_hint:0.9]"),
    ("Originally estimated 2 sprints. Ended up taking 7. Classic software estimation.",
     "(task, original_estimate, 2 sprints) [confidence:high, source:Conversation, weight_hint:0.85]\n(task, actual_duration, 7 sprints) [confidence:high, source:Conversation, weight_hint:0.9]\n(estimate, accuracy, 3.5x underestimate) [confidence:high, source:Inference, weight_hint:0.85]"),
    
    # Timezone / scheduling complexity
    ("Standup is 9am SF time which is midnight for the Singapore team. Nobody's happy.",
     "(standup, time, 9am SF / midnight Singapore) [confidence:high, source:Conversation, weight_hint:0.9]\n(scheduling, causes, dissatisfaction) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("EU data must be deleted within 30 days of request per GDPR. Our current process takes 45 days.",
     "(GDPR, requires, deletion within 30 days) [confidence:high, source:Document, weight_hint:0.95]\n(current process, takes, 45 days for deletion) [confidence:high, source:Conversation, weight_hint:0.9]\n(team, non-compliant_with, GDPR deletion timeline) [confidence:high, source:Inference, weight_hint:0.9]"),
    
    # Before/after patterns
    ("Before the migration: 3 nines uptime. During the migration: total chaos. After: 4 nines.",
     "(uptime, before_migration, 99.9%) [confidence:high, source:Conversation, weight_hint:0.85]\n(migration_period, status, chaotic) [confidence:high, source:Conversation, weight_hint:0.85]\n(uptime, after_migration, 99.99%) [confidence:high, source:Conversation, weight_hint:0.9]"),
    ("Pre-pandemic we were fully in-office. Then fully remote. Now hybrid 3 days/week.",
     "(work mode, pre-pandemic, fully in-office) [confidence:high, source:Conversation, weight_hint:0.85]\n(work mode, during_pandemic, fully remote) [confidence:high, source:Conversation, weight_hint:0.85]\n(work mode, current, hybrid 3 days/week) [confidence:high, source:Conversation, weight_hint:0.9]"),
    
    # Relative time
    ("We merged that PR yesterday but the deploy hasn't gone out yet.",
     "(PR, merged, yesterday) [confidence:high, source:Conversation, weight_hint:0.9]\n(deploy, status, not yet deployed) [confidence:high, source:Conversation, weight_hint:0.9]"),
    ("Three days ago the disk was 60% full. Now it's 95%. Something's writing a LOT of data.",
     "(disk usage, 3_days_ago, 60%) [confidence:high, source:Conversation, weight_hint:0.85]\n(disk usage, now, 95%) [confidence:high, source:Conversation, weight_hint:0.9]\n(unusual data writing, detected, true) [confidence:high, source:Inference, weight_hint:0.85]"),
    ("Last Christmas the site went down for 6 hours. Year before that it was 12 hours. We're getting better at least.",
     "(site outage, last_Christmas, 6 hours) [confidence:high, source:Conversation, weight_hint:0.85]\n(site outage, Christmas_before_last, 12 hours) [confidence:high, source:Conversation, weight_hint:0.85]\n(outage duration, trend, improving) [confidence:high, source:Conversation, weight_hint:0.85]"),
    
    # Recurring events
    ("Prod goes sideways every time we do a major release. It's basically tradition at this point.",
     "(production issues, occur_after, major releases) [confidence:high, source:Conversation, weight_hint:0.9, note:recurring pattern]\n(pattern, frequency, every major release) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("Memory usage creeps up throughout the week and we restart the service every Sunday night.",
     "(memory usage, pattern, increases throughout week) [confidence:high, source:Observation, weight_hint:0.9]\n(service restart, schedule, every Sunday night) [confidence:high, source:Conversation, weight_hint:0.9]\n(memory leak, likely_present, true) [confidence:high, source:Inference, weight_hint:0.85]"),
    
    # Expiration / lifecycle
    ("SSL cert expires March 1. Let's Encrypt should auto-renew 30 days before but check anyway.",
     "(SSL cert, expires, March 1) [confidence:high, source:Conversation, weight_hint:0.9]\n(Let's Encrypt, auto_renews, 30 days before expiry) [confidence:high, source:Conversation, weight_hint:0.85]\n(manual verification, recommended, true) [confidence:high, source:Conversation, weight_hint:0.8]"),
    ("Free tier access expires after 12 months. Then it's $99/month or $999/year.",
     "(free tier, duration, 12 months) [confidence:high, source:Conversation, weight_hint:0.9]\n(paid tier, monthly_price, $99) [confidence:high, source:Conversation, weight_hint:0.9]\n(paid tier, annual_price, $999) [confidence:high, source:Conversation, weight_hint:0.9]"),
    ("The API key rotates every 90 days. Last rotation was January 10.",
     "(API key, rotation_frequency, every 90 days) [confidence:high, source:Conversation, weight_hint:0.9]\n(last rotation, date, January 10) [confidence:high, source:Conversation, weight_hint:0.9]\n(next rotation, due, around April 10) [confidence:high, source:Inference, weight_hint:0.85]"),
    
    # More variety
    ("Meeting at 2, pushback to 2:30, then 3, then 'let's just do async'.",
     "(meeting, initially_scheduled_for, 2pm) [confidence:high, source:Conversation, weight_hint:0.7]\n(meeting, rescheduled_to, 2:30pm) [confidence:high, source:Conversation, weight_hint:0.7]\n(meeting, rescheduled_to, 3pm) [confidence:high, source:Conversation, weight_hint:0.7]\n(meeting, final_decision, async instead) [confidence:high, source:Conversation, weight_hint:0.9]"),
    ("Year 1: build it. Year 2: scale it. Year 3: figure out why we built it.",
     "(year_1, focus, building) [confidence:high, source:Conversation, weight_hint:0.85]\n(year_2, focus, scaling) [confidence:high, source:Conversation, weight_hint:0.85]\n(year_3, focus, questioning purpose) [confidence:high, source:Conversation, weight_hint:0.8, note:humorous/self-aware]"),
    ("PR was opened 3 weeks ago. 47 comments. Still no approval. We love thorough reviews.",
     "(PR, opened, 3 weeks ago) [confidence:high, source:Conversation, weight_hint:0.9]\n(PR, comment_count, 47) [confidence:high, source:Conversation, weight_hint:0.85]\n(PR, approval_status, not approved) [confidence:high, source:Conversation, weight_hint:0.9]\n(speaker, views, review process as too slow) [confidence:high, source:Conversation, weight_hint:0.8, note:sarcastic]"),
    ("Q1 revenue: $2.1M. Q2: $2.8M. Q3: $3.4M. Q4 projecting $4M if the enterprise deal closes.",
     "(Q1 revenue, amount, $2.1M) [confidence:high, source:Conversation, weight_hint:0.9]\n(Q2 revenue, amount, $2.8M) [confidence:high, source:Conversation, weight_hint:0.9]\n(Q3 revenue, amount, $3.4M) [confidence:high, source:Conversation, weight_hint:0.9]\n(Q4 revenue, projected, $4M) [confidence:medium, source:Conversation, weight_hint:0.7, note:conditional on enterprise deal]"),
    ("In 2020 we had 100 users. 2021: 1,000. 2022: 10,000. 2023: hit a wall at 15,000.",
     "(users, count_in_2020, 100) [confidence:high, source:Conversation, weight_hint:0.85]\n(users, count_in_2021, 1,000) [confidence:high, source:Conversation, weight_hint:0.85]\n(users, count_in_2022, 10,000) [confidence:high, source:Conversation, weight_hint:0.85]\n(users, count_in_2023, 15,000) [confidence:high, source:Conversation, weight_hint:0.85]\n(growth, plateau_at, 15,000 in 2023) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("Feature flag was enabled for 10% of users on Monday. 25% Wednesday. Full rollout Friday if no issues.",
     "(feature flag, Monday, 10% of users) [confidence:high, source:Conversation, weight_hint:0.9]\n(feature flag, Wednesday, 25% of users) [confidence:high, source:Conversation, weight_hint:0.9]\n(feature flag, Friday_plan, 100% rollout) [confidence:medium, source:Conversation, weight_hint:0.8, note:conditional on no issues]"),
    ("Onboarding takes 3 months for backend engineers, 2 months for frontend, 4 months for infra.",
     "(onboarding, backend_engineers, 3 months) [confidence:high, source:Conversation, weight_hint:0.85]\n(onboarding, frontend_engineers, 2 months) [confidence:high, source:Conversation, weight_hint:0.85]\n(onboarding, infra_engineers, 4 months) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("The legacy system was written in 2008. Last meaningful update was 2014. We're afraid to touch it.",
     "(legacy system, created, 2008) [confidence:high, source:Conversation, weight_hint:0.85]\n(legacy system, last_updated, 2014) [confidence:high, source:Conversation, weight_hint:0.85]\n(legacy system, current_status, maintained but feared) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("Sprint velocity was 40 points in January. February dropped to 25 because of on-call rotations.",
     "(sprint velocity, January, 40 points) [confidence:high, source:Conversation, weight_hint:0.9]\n(sprint velocity, February, 25 points) [confidence:high, source:Conversation, weight_hint:0.9]\n(velocity drop, caused_by, on-call rotations) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("Database was created in 2016 and has never been vacuumed. I wish I was joking.",
     "(database, created, 2016) [confidence:high, source:Conversation, weight_hint:0.9]\n(database, vacuumed, never) [confidence:high, source:Conversation, weight_hint:0.9, note:speaker finds this alarming]"),
    ("We're running the November build in production. It's April.",
     "(production, running, November build) [confidence:high, source:Conversation, weight_hint:0.9]\n(current month, is, April) [confidence:high, source:Conversation, weight_hint:0.9]\n(production, outdated_by, ~5 months) [confidence:high, source:Inference, weight_hint:0.9]"),
    ("Standup was 5 minutes when we started. Now it's 45 minutes. 'Standup' is generous.",
     "(standup, initial_duration, 5 minutes) [confidence:high, source:Conversation, weight_hint:0.85]\n(standup, current_duration, 45 minutes) [confidence:high, source:Conversation, weight_hint:0.9]\n(standup, has_grown_excessively, true) [confidence:high, source:Conversation, weight_hint:0.85]"),
]

# Science temporal
science_temporal = [
    ("The experiment ran from March to June. Results were analyzed July-August. Paper submitted in September.",
     "(experiment, duration, March to June) [confidence:high, source:Conversation, weight_hint:0.9]\n(analysis, duration, July to August) [confidence:high, source:Conversation, weight_hint:0.9]\n(paper, submitted, September) [confidence:high, source:Conversation, weight_hint:0.9]"),
    ("Einstein published special relativity in 1905 and general relativity in 1915. Ten years between them.",
     "(Einstein, published, special relativity) [confidence:high, source:Document, weight_hint:0.95, valid_from:1905]\n(Einstein, published, general relativity) [confidence:high, source:Document, weight_hint:0.95, valid_from:1915]\n(gap between publications, duration, 10 years) [confidence:high, source:Inference, weight_hint:0.95]"),
    ("The half-life of Carbon-14 is 5,730 years. Useful for dating samples up to about 50,000 years old.",
     "(Carbon-14, half_life, 5,730 years) [confidence:high, source:Document, weight_hint:0.95]\n(Carbon-14 dating, useful_for, samples up to ~50,000 years) [confidence:high, source:Document, weight_hint:0.9]"),
    ("Moore's Law held for about 50 years. It's been slowing since around 2015.",
     "(Moore's Law, held_for, ~50 years) [confidence:high, source:Conversation, weight_hint:0.85]\n(Moore's Law, slowing_since, ~2015) [confidence:high, source:Conversation, weight_hint:0.8]"),
]

# Personal temporal
personal_temporal = [
    ("Started at the company in March 2021. Got promoted last June. Thinking about leaving now.",
     "(speaker, joined_company, March 2021) [confidence:high, source:Conversation, weight_hint:0.9]\n(speaker, promoted, last June) [confidence:high, source:Conversation, weight_hint:0.9]\n(speaker, considering, leaving) [confidence:high, source:Conversation, weight_hint:0.8, valid_from:current]"),
    ("I used to love Java. Then I discovered Kotlin. Now I can't go back.",
     "(speaker, previously_loved, Java) [confidence:high, source:Conversation, weight_hint:0.8]\n(speaker, discovered, Kotlin) [confidence:high, source:Conversation, weight_hint:0.85]\n(speaker, current_preference, Kotlin over Java) [confidence:high, source:Conversation, weight_hint:0.9]"),
    ("Learning curve: first month was hell. By month 3 I was productive. Month 6, I was mentoring others.",
     "(learning, month_1, very difficult) [confidence:high, source:Conversation, weight_hint:0.85]\n(learning, month_3, productive) [confidence:high, source:Conversation, weight_hint:0.85]\n(learning, month_6, mentoring others) [confidence:high, source:Conversation, weight_hint:0.85]"),
]

# Business temporal
biz_temporal = [
    ("Series A was $5M in 2020. Series B was $20M in 2022. We're raising Series C now, targeting $50M.",
     "(Series A, amount, $5M) [confidence:high, source:Conversation, weight_hint:0.9, valid_from:2020]\n(Series B, amount, $20M) [confidence:high, source:Conversation, weight_hint:0.9, valid_from:2022]\n(Series C, target, $50M) [confidence:high, source:Conversation, weight_hint:0.85, valid_from:current]"),
    ("Competitor launched their product 6 months before us. They have 2x our market share but we're growing faster.",
     "(competitor, launched, 6 months before us) [confidence:high, source:Conversation, weight_hint:0.85]\n(competitor, market_share, 2x ours) [confidence:high, source:Conversation, weight_hint:0.8]\n(our growth rate, compared_to_competitor, faster) [confidence:high, source:Conversation, weight_hint:0.8]"),
    ("Churn was 8% monthly in Q1. We fixed onboarding and got it to 3% by Q3.",
     "(churn rate, Q1, 8% monthly) [confidence:high, source:Conversation, weight_hint:0.9]\n(churn rate, Q3, 3% monthly) [confidence:high, source:Conversation, weight_hint:0.9]\n(onboarding fix, reduced_churn, from 8% to 3%) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("Support tickets doubled after the update. Took 2 weeks to get back to normal levels.",
     "(support tickets, doubled_after, update) [confidence:high, source:Conversation, weight_hint:0.9]\n(recovery, duration, 2 weeks) [confidence:high, source:Conversation, weight_hint:0.85]"),
]

for text, output in temporal_examples + science_temporal + personal_temporal + biz_temporal:
    decompose7.append({"input": f"[DECOMPOSE] {text}", "output": output, "format": "temporal", "source_article": "synthetic"})

# Pad with more temporal variety
more_temporal = [
    ("Alert fired at 2:47am. Acknowledged at 3:15am. Resolved at 5:02am. Postmortem scheduled for Thursday.",
     "(alert, fired_at, 2:47am) [confidence:high, source:Observation, weight_hint:0.95]\n(alert, acknowledged_at, 3:15am) [confidence:high, source:Observation, weight_hint:0.95]\n(issue, resolved_at, 5:02am) [confidence:high, source:Observation, weight_hint:0.95]\n(time_to_acknowledge, duration, 28 minutes) [confidence:high, source:Inference, weight_hint:0.9]\n(time_to_resolve, duration, ~2h15m) [confidence:high, source:Inference, weight_hint:0.9]\n(postmortem, scheduled_for, Thursday) [confidence:high, source:Conversation, weight_hint:0.9]"),
    ("The feature was deprecated in v2.5, soft-removed in v3.0, and hard-removed in v4.0.",
     "(feature, deprecated_in, v2.5) [confidence:high, source:Document, weight_hint:0.9]\n(feature, soft_removed_in, v3.0) [confidence:high, source:Document, weight_hint:0.9]\n(feature, hard_removed_in, v4.0) [confidence:high, source:Document, weight_hint:0.9]"),
    ("We migrated 500 tables over 3 weekends. First weekend: 200 tables. Second: 200. Third: the remaining 100 plus data validation.",
     "(migration, total_tables, 500) [confidence:high, source:Conversation, weight_hint:0.9]\n(migration, total_duration, 3 weekends) [confidence:high, source:Conversation, weight_hint:0.9]\n(weekend_1, tables, 200) [confidence:high, source:Conversation, weight_hint:0.85]\n(weekend_2, tables, 200) [confidence:high, source:Conversation, weight_hint:0.85]\n(weekend_3, tables, 100 + data validation) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("Daylight saving time broke our scheduler again. Every spring and fall, like clockwork. Pun intended.",
     "(DST, breaks, scheduler) [confidence:high, source:Conversation, weight_hint:0.9]\n(breakage, frequency, every spring and fall) [confidence:high, source:Conversation, weight_hint:0.9, note:recurring known issue]"),
    ("Token expires in 1 hour. Refresh token lasts 7 days. If both expire, user has to re-authenticate.",
     "(access token, TTL, 1 hour) [confidence:high, source:Conversation, weight_hint:0.9]\n(refresh token, TTL, 7 days) [confidence:high, source:Conversation, weight_hint:0.9]\n(re-authentication, required_when, both tokens expired) [confidence:high, source:Conversation, weight_hint:0.9]"),
    ("Build time: 3 seconds with Go, 30 seconds with Rust, 3 minutes with C++. Pick your tradeoff.",
     "(build time, Go, 3 seconds) [confidence:high, source:Conversation, weight_hint:0.85]\n(build time, Rust, 30 seconds) [confidence:high, source:Conversation, weight_hint:0.85]\n(build time, C++, 3 minutes) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("Marketing wants the blog post by Monday. Design needs Wednesday for the graphics. So realistically, Friday.",
     "(blog post, marketing_deadline, Monday) [confidence:high, source:Conversation, weight_hint:0.85]\n(graphics, design_needs_until, Wednesday) [confidence:high, source:Conversation, weight_hint:0.85]\n(realistic completion, estimate, Friday) [confidence:high, source:Conversation, weight_hint:0.8]"),
    ("Provisioning a new environment used to take 2 weeks. With Terraform it's 20 minutes.",
     "(environment provisioning, previous_duration, 2 weeks) [confidence:high, source:Conversation, weight_hint:0.85]\n(environment provisioning, current_duration, 20 minutes) [confidence:high, source:Conversation, weight_hint:0.9]\n(Terraform, enabled, faster provisioning) [confidence:high, source:Inference, weight_hint:0.9]"),
    ("The data pipeline processes yesterday's data by 6am. If it's late, the analytics dashboard shows stale data all day.",
     "(data pipeline, processes, yesterday's data) [confidence:high, source:Conversation, weight_hint:0.9]\n(data pipeline, deadline, 6am) [confidence:high, source:Conversation, weight_hint:0.9]\n(late pipeline, causes, stale analytics dashboard) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("We went from monorepo to multirepo in 2020 and back to monorepo in 2023. Circle of life.",
     "(repository structure, was, monorepo) [confidence:high, source:Conversation, weight_hint:0.8, valid_until:2020]\n(repository structure, changed_to, multirepo in 2020) [confidence:high, source:Conversation, weight_hint:0.85]\n(repository structure, reverted_to, monorepo in 2023) [confidence:high, source:Conversation, weight_hint:0.9]"),
]
for text, output in more_temporal:
    decompose7.append({"input": f"[DECOMPOSE] {text}", "output": output, "format": "temporal", "source_article": "synthetic"})

# More padding — schedule, timeline, lifecycle examples
extra_temporal = [
    ("Code freeze December 15. No changes until January 3 except P0 hotfixes.",
     "(code freeze, starts, December 15) [confidence:high, source:Conversation, weight_hint:0.95]\n(code freeze, ends, January 3) [confidence:high, source:Conversation, weight_hint:0.95]\n(P0 hotfixes, exempt_from, code freeze) [confidence:high, source:Conversation, weight_hint:0.9]"),
    ("Page load went from 8 seconds to 2 seconds after we added CDN. Then to 800ms after image optimization.",
     "(page load, initial, 8 seconds) [confidence:high, source:Conversation, weight_hint:0.85]\n(page load, after_CDN, 2 seconds) [confidence:high, source:Conversation, weight_hint:0.9]\n(page load, after_image_optimization, 800ms) [confidence:high, source:Conversation, weight_hint:0.9]"),
    ("The bug was introduced in commit abc123 on March 5 and wasn't caught until the May 20 release.",
     "(bug, introduced_in, commit abc123) [confidence:high, source:Conversation, weight_hint:0.9]\n(bug, introduced_on, March 5) [confidence:high, source:Conversation, weight_hint:0.9]\n(bug, discovered_on, May 20 release) [confidence:high, source:Conversation, weight_hint:0.9]\n(bug, undetected_for, ~2.5 months) [confidence:high, source:Inference, weight_hint:0.85]"),
    ("Election of 1800 took from November to February to resolve because of the tie between Jefferson and Burr.",
     "(Election of 1800, started, November) [confidence:high, source:Document, weight_hint:0.9]\n(Election of 1800, resolved, February) [confidence:high, source:Document, weight_hint:0.9]\n(delay, caused_by, tie between Jefferson and Burr) [confidence:high, source:Document, weight_hint:0.9]"),
    ("Plant the seeds in April. First sprouts in 2 weeks. Harvest in August. Total growing season: 4-5 months.",
     "(planting, time, April) [confidence:high, source:Conversation, weight_hint:0.85]\n(first sprouts, appear_after, 2 weeks) [confidence:high, source:Conversation, weight_hint:0.85]\n(harvest, time, August) [confidence:high, source:Conversation, weight_hint:0.85]\n(growing season, duration, 4-5 months) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("Started the Pomodoro at 10:00. First break at 10:25. Back at 10:30. Done at 10:55. Repeat.",
     "(Pomodoro, start, 10:00) [confidence:high, source:Conversation, weight_hint:0.85]\n(Pomodoro, first_break, 10:25) [confidence:high, source:Conversation, weight_hint:0.85]\n(Pomodoro, work_session, 25 minutes) [confidence:high, source:Inference, weight_hint:0.9]\n(Pomodoro, break_duration, 5 minutes) [confidence:high, source:Inference, weight_hint:0.9]"),
    ("The stock was at $50 in January, peaked at $120 in March, crashed to $30 in April, now trading at $65.",
     "(stock price, January, $50) [confidence:high, source:Conversation, weight_hint:0.85]\n(stock price, March_peak, $120) [confidence:high, source:Conversation, weight_hint:0.85]\n(stock price, April_crash, $30) [confidence:high, source:Conversation, weight_hint:0.85]\n(stock price, current, $65) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("Bake at 350°F for 25 minutes. Let cool for 10. Frost and refrigerate for at least 2 hours before serving.",
     "(baking, temperature, 350°F) [confidence:high, source:Document, weight_hint:0.9]\n(baking, duration, 25 minutes) [confidence:high, source:Document, weight_hint:0.9]\n(cooling, duration, 10 minutes) [confidence:high, source:Document, weight_hint:0.9]\n(refrigeration_after_frosting, minimum, 2 hours) [confidence:high, source:Document, weight_hint:0.9]"),
    ("Novel draft: 3 months. Editing: 6 months. Agent search: 1 year. Publishing: another year. Writing is the easy part.",
     "(novel draft, duration, 3 months) [confidence:high, source:Conversation, weight_hint:0.85]\n(editing, duration, 6 months) [confidence:high, source:Conversation, weight_hint:0.85]\n(agent search, duration, 1 year) [confidence:high, source:Conversation, weight_hint:0.85]\n(publishing, duration, 1 year) [confidence:high, source:Conversation, weight_hint:0.85]\n(writing, assessed_as, the easy part) [confidence:high, source:Conversation, weight_hint:0.8]"),
    ("Dinosaurs went extinct 66 million years ago. Humans showed up ~300,000 years ago. We've been doing software for about 70 years.",
     "(dinosaur extinction, time, 66 million years ago) [confidence:high, source:Document, weight_hint:0.95]\n(humans, appeared, ~300,000 years ago) [confidence:high, source:Document, weight_hint:0.9]\n(software, age, ~70 years) [confidence:high, source:Document, weight_hint:0.85]"),
]
for text, output in extra_temporal:
    decompose7.append({"input": f"[DECOMPOSE] {text}", "output": output, "format": "temporal", "source_article": "synthetic"})

# More padding to get closer to 200
even_more_temporal = [
    ("Morning: write code. Afternoon: meetings. Evening: fix what the meetings decided to change. Repeat daily.",
     "(schedule, morning, write code) [confidence:high, source:Conversation, weight_hint:0.85]\n(schedule, afternoon, meetings) [confidence:high, source:Conversation, weight_hint:0.85]\n(schedule, evening, fix changes from meetings) [confidence:high, source:Conversation, weight_hint:0.85]\n(pattern, frequency, daily) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("Project Orion: Phase 1 complete. Phase 2 starts next month. Phase 3 is Q4. Total timeline: 18 months.",
     "(Project Orion Phase 1, status, complete) [confidence:high, source:Conversation, weight_hint:0.9]\n(Project Orion Phase 2, starts, next month) [confidence:high, source:Conversation, weight_hint:0.9]\n(Project Orion Phase 3, starts, Q4) [confidence:high, source:Conversation, weight_hint:0.85]\n(Project Orion, total_timeline, 18 months) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("Customer signed in January. Onboarded in February. First support ticket in March. Churned by June.",
     "(customer, signed, January) [confidence:high, source:Conversation, weight_hint:0.85]\n(customer, onboarded, February) [confidence:high, source:Conversation, weight_hint:0.85]\n(customer, first_support_ticket, March) [confidence:high, source:Conversation, weight_hint:0.85]\n(customer, churned, June) [confidence:high, source:Conversation, weight_hint:0.85]\n(customer lifecycle, total, ~6 months) [confidence:high, source:Inference, weight_hint:0.85]"),
    ("Data retention: 90 days hot storage, 1 year warm, 7 years cold for compliance.",
     "(data retention, hot_storage, 90 days) [confidence:high, source:Conversation, weight_hint:0.9]\n(data retention, warm_storage, 1 year) [confidence:high, source:Conversation, weight_hint:0.9]\n(data retention, cold_storage, 7 years) [confidence:high, source:Conversation, weight_hint:0.9]\n(cold storage, purpose, compliance) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("Sprint 1-3: foundation. Sprint 4-6: core features. Sprint 7-8: polish. Sprint 9: launch prep. Sprint 10: launch.",
     "(sprints 1-3, focus, foundation) [confidence:high, source:Conversation, weight_hint:0.85]\n(sprints 4-6, focus, core features) [confidence:high, source:Conversation, weight_hint:0.85]\n(sprints 7-8, focus, polish) [confidence:high, source:Conversation, weight_hint:0.85]\n(sprint 9, focus, launch prep) [confidence:high, source:Conversation, weight_hint:0.85]\n(sprint 10, focus, launch) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("The earth formed 4.5 billion years ago. Life appeared 3.8 billion years ago. Complex life only 600 million years ago.",
     "(Earth, formed, 4.5 billion years ago) [confidence:high, source:Document, weight_hint:0.95]\n(life, appeared, 3.8 billion years ago) [confidence:high, source:Document, weight_hint:0.9]\n(complex life, appeared, 600 million years ago) [confidence:high, source:Document, weight_hint:0.9]"),
    ("Interview pipeline: phone screen (30 min), take-home (2-4 hours), on-site (4 hours), decision within 1 week.",
     "(phone screen, duration, 30 minutes) [confidence:high, source:Conversation, weight_hint:0.9]\n(take-home, duration, 2-4 hours) [confidence:high, source:Conversation, weight_hint:0.9]\n(on-site, duration, 4 hours) [confidence:high, source:Conversation, weight_hint:0.9]\n(decision, timeline, within 1 week of on-site) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("January: planning. February: development. March: testing. April: 'why didn't we plan better in January?'",
     "(January, activity, planning) [confidence:high, source:Conversation, weight_hint:0.85]\n(February, activity, development) [confidence:high, source:Conversation, weight_hint:0.85]\n(March, activity, testing) [confidence:high, source:Conversation, weight_hint:0.85]\n(April, realization, insufficient planning) [confidence:high, source:Conversation, weight_hint:0.8, note:humorous/self-critical]"),
    ("Backup runs at midnight UTC. Takes 45 minutes. Replication lag spikes during backup window.",
     "(backup, runs_at, midnight UTC) [confidence:high, source:Conversation, weight_hint:0.9]\n(backup, duration, 45 minutes) [confidence:high, source:Conversation, weight_hint:0.9]\n(replication lag, spikes_during, backup window) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("Warranty: 1 year standard. 3 years with premium plan. Extended to 5 years for enterprise.",
     "(warranty, standard, 1 year) [confidence:high, source:Conversation, weight_hint:0.9]\n(warranty, premium, 3 years) [confidence:high, source:Conversation, weight_hint:0.9]\n(warranty, enterprise, 5 years) [confidence:high, source:Conversation, weight_hint:0.9]"),
]
for text, output in even_more_temporal:
    decompose7.append({"input": f"[DECOMPOSE] {text}", "output": output, "format": "temporal", "source_article": "synthetic"})

# Final padding
final_temporal = [
    ("Docker image build: 2 min local, 8 min CI. We need to optimize the CI cache.",
     "(Docker build, local_duration, 2 minutes) [confidence:high, source:Conversation, weight_hint:0.9]\n(Docker build, CI_duration, 8 minutes) [confidence:high, source:Conversation, weight_hint:0.9]\n(CI cache, needs, optimization) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("The conference is in 3 weeks. CFP closed 2 months ago. Speaker notifications went out last week.",
     "(conference, in, 3 weeks) [confidence:high, source:Conversation, weight_hint:0.9]\n(CFP, closed, 2 months ago) [confidence:high, source:Conversation, weight_hint:0.85]\n(speaker notifications, sent, last week) [confidence:high, source:Conversation, weight_hint:0.9]"),
    ("Took 2 years to build the v1. 6 months to realize we built the wrong thing. 1 year to rebuild.",
     "(v1, build_duration, 2 years) [confidence:high, source:Conversation, weight_hint:0.85]\n(realization, wrong_product, after 6 months) [confidence:high, source:Conversation, weight_hint:0.85]\n(rebuild, duration, 1 year) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("Database migration at 3am Saturday. Estimated 4-hour window. Rollback deadline is 5am or we go forward.",
     "(database migration, scheduled_for, 3am Saturday) [confidence:high, source:Conversation, weight_hint:0.9]\n(maintenance window, duration, 4 hours) [confidence:high, source:Conversation, weight_hint:0.85]\n(rollback deadline, time, 5am) [confidence:high, source:Conversation, weight_hint:0.9]"),
    ("Response time P50: 50ms. P95: 200ms. P99: 2 seconds. That P99 is killing us.",
     "(response time, P50, 50ms) [confidence:high, source:Conversation, weight_hint:0.9]\n(response time, P95, 200ms) [confidence:high, source:Conversation, weight_hint:0.9]\n(response time, P99, 2 seconds) [confidence:high, source:Conversation, weight_hint:0.9]\n(P99 latency, assessed_as, problematic) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("Project started Q2 2024. Should've been done Q4 2024. New ETA: Q2 2025. A full year of scope creep.",
     "(project, started, Q2 2024) [confidence:high, source:Conversation, weight_hint:0.9]\n(project, original_deadline, Q4 2024) [confidence:high, source:Conversation, weight_hint:0.85]\n(project, new_ETA, Q2 2025) [confidence:high, source:Conversation, weight_hint:0.9]\n(delay, cause, scope creep) [confidence:high, source:Conversation, weight_hint:0.85]\n(delay, duration, 1 year) [confidence:high, source:Inference, weight_hint:0.9]"),
    ("DNS propagation: usually 15 minutes. Sometimes up to 48 hours. Always on a Friday afternoon.",
     "(DNS propagation, typical_duration, 15 minutes) [confidence:high, source:Conversation, weight_hint:0.85]\n(DNS propagation, worst_case, up to 48 hours) [confidence:high, source:Conversation, weight_hint:0.85]\n(DNS issues, tend_to_occur, Friday afternoon) [confidence:medium, source:Conversation, weight_hint:0.7, note:humorous observation]"),
    ("First 1000 users: 18 months. Next 10,000: 6 months. Next 100,000: 3 months. Exponential growth is wild.",
     "(first 1000 users, time, 18 months) [confidence:high, source:Conversation, weight_hint:0.85]\n(first 10,000 users, time, 6 months after 1000) [confidence:high, source:Conversation, weight_hint:0.85]\n(first 100,000 users, time, 3 months after 10,000) [confidence:high, source:Conversation, weight_hint:0.85]\n(user growth, pattern, exponential) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("CI was green at 9am. Red by 9:15. Green again at 9:30. Red at 10. Flaky tests are my nemesis.",
     "(CI, status_at_9am, green) [confidence:high, source:Observation, weight_hint:0.85]\n(CI, status_at_9:15, red) [confidence:high, source:Observation, weight_hint:0.85]\n(CI, status_at_9:30, green) [confidence:high, source:Observation, weight_hint:0.85]\n(CI, status_at_10, red) [confidence:high, source:Observation, weight_hint:0.85]\n(CI, has, flaky tests) [confidence:high, source:Inference, weight_hint:0.9]"),
    ("Climate target: net zero by 2050. Interim target: 50% reduction by 2030. Current: 12% reduction since baseline.",
     "(climate target, final, net zero by 2050) [confidence:high, source:Document, weight_hint:0.9]\n(climate target, interim, 50% reduction by 2030) [confidence:high, source:Document, weight_hint:0.9]\n(current progress, reduction, 12% since baseline) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("Incident timeline: 14:00 deploy. 14:05 first alert. 14:08 investigation started. 14:22 root cause found. 14:25 fix deployed. 14:30 all clear.",
     "(deploy, time, 14:00) [confidence:high, source:Observation, weight_hint:0.95]\n(first alert, time, 14:05) [confidence:high, source:Observation, weight_hint:0.95]\n(investigation, started, 14:08) [confidence:high, source:Observation, weight_hint:0.95]\n(root cause, found_at, 14:22) [confidence:high, source:Observation, weight_hint:0.95]\n(fix, deployed_at, 14:25) [confidence:high, source:Observation, weight_hint:0.95]\n(all clear, time, 14:30) [confidence:high, source:Observation, weight_hint:0.95]\n(total incident duration, time, 30 minutes) [confidence:high, source:Inference, weight_hint:0.95]"),
]
for text, output in final_temporal:
    decompose7.append({"input": f"[DECOMPOSE] {text}", "output": output, "format": "temporal", "source_article": "synthetic"})

w(f"{BASE}/decompose/batch7-temporal.jsonl", decompose7)

#####################################################################
# DECOMPOSE BATCH 8 — Relational
#####################################################################
decompose8 = []

relational_examples = [
    # Org hierarchies
    ("CEO → VP Engineering → Director of Backend → Tech Lead → Senior Engineers. Classic pyramid.",
     "(CEO, manages, VP Engineering) [confidence:high, source:Conversation, weight_hint:0.9]\n(VP Engineering, manages, Director of Backend) [confidence:high, source:Conversation, weight_hint:0.9]\n(Director of Backend, manages, Tech Lead) [confidence:high, source:Conversation, weight_hint:0.9]\n(Tech Lead, manages, Senior Engineers) [confidence:high, source:Conversation, weight_hint:0.9]\n(org structure, type, pyramid/hierarchical) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("Sarah reports to Mike. Mike reports to the CTO. The CTO reports to the board. Sarah's team includes 4 engineers.",
     "(Sarah, reports_to, Mike) [confidence:high, source:Conversation, weight_hint:0.9]\n(Mike, reports_to, CTO) [confidence:high, source:Conversation, weight_hint:0.9]\n(CTO, reports_to, board) [confidence:high, source:Conversation, weight_hint:0.9]\n(Sarah's team, size, 4 engineers) [confidence:high, source:Conversation, weight_hint:0.9]"),
    ("Platform team owns infrastructure. Product team owns features. Neither owns the deployment pipeline so it rots.",
     "(Platform team, owns, infrastructure) [confidence:high, source:Conversation, weight_hint:0.9]\n(Product team, owns, features) [confidence:high, source:Conversation, weight_hint:0.9]\n(deployment pipeline, owned_by, nobody) [confidence:high, source:Conversation, weight_hint:0.9]\n(deployment pipeline, condition, deteriorating) [confidence:high, source:Conversation, weight_hint:0.85]"),
    
    # Family trees / personal relationships
    ("My sister's husband's brother works at Google. That's how we got the referral.",
     "(speaker's sister, married_to, someone) [confidence:high, source:Conversation, weight_hint:0.8]\n(sister's husband, has_brother, someone at Google) [confidence:high, source:Conversation, weight_hint:0.8]\n(Google referral, obtained_through, family connection) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("Tom mentors Alice, who mentors Bob, who mentors Carol. It's mentors all the way down.",
     "(Tom, mentors, Alice) [confidence:high, source:Conversation, weight_hint:0.9]\n(Alice, mentors, Bob) [confidence:high, source:Conversation, weight_hint:0.9]\n(Bob, mentors, Carol) [confidence:high, source:Conversation, weight_hint:0.9]\n(mentorship, structure, chain/cascading) [confidence:high, source:Conversation, weight_hint:0.85]"),
    
    # Dependency chains
    ("Auth service depends on Redis. Redis depends on the network layer. Network layer depends on DNS. DNS depends on... prayers.",
     "(Auth service, depends_on, Redis) [confidence:high, source:Conversation, weight_hint:0.9]\n(Redis, depends_on, network layer) [confidence:high, source:Conversation, weight_hint:0.9]\n(network layer, depends_on, DNS) [confidence:high, source:Conversation, weight_hint:0.9]\n(DNS, dependency_chain, critical foundation) [confidence:high, source:Inference, weight_hint:0.85]"),
    ("Frontend → API Gateway → Auth Service → User Service → PostgreSQL. Any break in the chain and the whole thing fails.",
     "(Frontend, calls, API Gateway) [confidence:high, source:Conversation, weight_hint:0.9]\n(API Gateway, calls, Auth Service) [confidence:high, source:Conversation, weight_hint:0.9]\n(Auth Service, calls, User Service) [confidence:high, source:Conversation, weight_hint:0.9]\n(User Service, uses, PostgreSQL) [confidence:high, source:Conversation, weight_hint:0.9]\n(dependency chain, failure_mode, single point of failure at any link) [confidence:high, source:Conversation, weight_hint:0.9]"),
    ("Package A requires B>=2.0. Package C requires B<2.0. Classic diamond dependency problem.",
     "(Package A, requires, B >= 2.0) [confidence:high, source:Conversation, weight_hint:0.9]\n(Package C, requires, B < 2.0) [confidence:high, source:Conversation, weight_hint:0.9]\n(A and C, have, conflicting dependency on B) [confidence:high, source:Inference, weight_hint:0.95]\n(problem, type, diamond dependency) [confidence:high, source:Conversation, weight_hint:0.9]"),
    
    # Causal chains
    ("The deploy failed because the tests timed out because the database was slow because the disk was full because nobody set up log rotation.",
     "(deploy, failed_because, tests timed out) [confidence:high, source:Conversation, weight_hint:0.9]\n(tests, timed_out_because, database was slow) [confidence:high, source:Conversation, weight_hint:0.9]\n(database, slow_because, disk was full) [confidence:high, source:Conversation, weight_hint:0.9]\n(disk, full_because, no log rotation) [confidence:high, source:Conversation, weight_hint:0.9]\n(root cause, is, missing log rotation) [confidence:high, source:Inference, weight_hint:0.95]"),
    ("High latency → users retry → more load → higher latency → more retries. Cascading failure.",
     "(high latency, causes, user retries) [confidence:high, source:Conversation, weight_hint:0.9]\n(user retries, cause, more load) [confidence:high, source:Conversation, weight_hint:0.9]\n(more load, causes, higher latency) [confidence:high, source:Conversation, weight_hint:0.9]\n(pattern, type, cascading failure / positive feedback loop) [confidence:high, source:Conversation, weight_hint:0.95]"),
    ("Burnout → lower code quality → more bugs → more on-call pages → more burnout. Vicious cycle.",
     "(burnout, leads_to, lower code quality) [confidence:high, source:Conversation, weight_hint:0.85]\n(lower code quality, leads_to, more bugs) [confidence:high, source:Conversation, weight_hint:0.85]\n(more bugs, leads_to, more on-call pages) [confidence:high, source:Conversation, weight_hint:0.85]\n(more on-call, leads_to, more burnout) [confidence:high, source:Conversation, weight_hint:0.85]\n(pattern, type, vicious cycle) [confidence:high, source:Conversation, weight_hint:0.9]"),
    
    # Comparisons
    ("Postgres is more mature than CockroachDB but CockroachDB handles distributed transactions natively. MySQL is fastest for reads.",
     "(Postgres, more_mature_than, CockroachDB) [confidence:high, source:Conversation, weight_hint:0.85]\n(CockroachDB, natively_handles, distributed transactions) [confidence:high, source:Conversation, weight_hint:0.85]\n(MySQL, fastest_for, reads) [confidence:high, source:Conversation, weight_hint:0.8]"),
    ("Go compiles fast, runs fast, but isn't as expressive as Rust. Rust is safer but harder to learn. Python is neither fast nor safe but everyone can write it.",
     "(Go, advantage, fast compilation and execution) [confidence:high, source:Conversation, weight_hint:0.85]\n(Go, disadvantage, less expressive than Rust) [confidence:high, source:Conversation, weight_hint:0.8]\n(Rust, advantage, safer) [confidence:high, source:Conversation, weight_hint:0.85]\n(Rust, disadvantage, harder to learn) [confidence:high, source:Conversation, weight_hint:0.85]\n(Python, advantage, easy to write/accessible) [confidence:high, source:Conversation, weight_hint:0.85]\n(Python, disadvantage, not fast or safe) [confidence:high, source:Conversation, weight_hint:0.8]"),
    ("AWS has the most services. GCP has the best ML tools. Azure has the best enterprise integration. All are expensive.",
     "(AWS, advantage, most services) [confidence:high, source:Conversation, weight_hint:0.8]\n(GCP, advantage, best ML tools) [confidence:high, source:Conversation, weight_hint:0.8]\n(Azure, advantage, best enterprise integration) [confidence:high, source:Conversation, weight_hint:0.8]\n(all cloud providers, disadvantage, expensive) [confidence:high, source:Conversation, weight_hint:0.85]"),
    
    # Complex relationships
    ("The API team builds the interface. The platform team provides the infrastructure. The product team defines requirements. QA validates everything. DevOps deploys it. Support handles the fallout.",
     "(API team, responsibility, builds interface) [confidence:high, source:Conversation, weight_hint:0.9]\n(Platform team, responsibility, provides infrastructure) [confidence:high, source:Conversation, weight_hint:0.9]\n(Product team, responsibility, defines requirements) [confidence:high, source:Conversation, weight_hint:0.9]\n(QA, responsibility, validates everything) [confidence:high, source:Conversation, weight_hint:0.9]\n(DevOps, responsibility, deploys) [confidence:high, source:Conversation, weight_hint:0.9]\n(Support, responsibility, handles fallout) [confidence:high, source:Conversation, weight_hint:0.9]"),
    ("Microservice A talks to B and C. B talks to D. C talks to D and E. D is the bottleneck because everything funnels through it.",
     "(A, communicates_with, B) [confidence:high, source:Conversation, weight_hint:0.9]\n(A, communicates_with, C) [confidence:high, source:Conversation, weight_hint:0.9]\n(B, communicates_with, D) [confidence:high, source:Conversation, weight_hint:0.9]\n(C, communicates_with, D) [confidence:high, source:Conversation, weight_hint:0.9]\n(C, communicates_with, E) [confidence:high, source:Conversation, weight_hint:0.9]\n(D, is, bottleneck) [confidence:high, source:Conversation, weight_hint:0.9, note:receives traffic from B and C]"),
    
    # Part-of / contains / is-a
    ("A Kubernetes cluster contains nodes. Nodes contain pods. Pods contain containers. Containers run processes.",
     "(Kubernetes cluster, contains, nodes) [confidence:high, source:Document, weight_hint:0.95]\n(node, contains, pods) [confidence:high, source:Document, weight_hint:0.95]\n(pod, contains, containers) [confidence:high, source:Document, weight_hint:0.95]\n(container, runs, processes) [confidence:high, source:Document, weight_hint:0.95]"),
    ("The monorepo has 5 packages: core, api, web, mobile, and shared. Core depends on nothing. Everything else depends on core and shared.",
     "(monorepo, contains, 5 packages) [confidence:high, source:Conversation, weight_hint:0.9]\n(packages, names, core, api, web, mobile, shared) [confidence:high, source:Conversation, weight_hint:0.9]\n(core, depends_on, nothing) [confidence:high, source:Conversation, weight_hint:0.9]\n(api, depends_on, core and shared) [confidence:high, source:Conversation, weight_hint:0.9]\n(web, depends_on, core and shared) [confidence:high, source:Conversation, weight_hint:0.9]\n(mobile, depends_on, core and shared) [confidence:high, source:Conversation, weight_hint:0.9]"),
    
    # Power dynamics / influence
    ("Technically the PM decides priority but in practice the CTO overrides whenever she wants.",
     "(PM, official_authority_over, priority decisions) [confidence:high, source:Conversation, weight_hint:0.8]\n(CTO, effectively_controls, priority decisions) [confidence:high, source:Conversation, weight_hint:0.9]\n(CTO, overrides, PM decisions) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("The architect designs it. The tech lead reviews it. The senior devs build it. The juniors test it. The customers find the real bugs.",
     "(architect, role, designs) [confidence:high, source:Conversation, weight_hint:0.9]\n(tech lead, role, reviews) [confidence:high, source:Conversation, weight_hint:0.9]\n(senior devs, role, builds) [confidence:high, source:Conversation, weight_hint:0.9]\n(juniors, role, tests) [confidence:high, source:Conversation, weight_hint:0.9]\n(customers, role, find real bugs) [confidence:high, source:Conversation, weight_hint:0.85, note:humorous but true]"),
    
    # Graph/network relationships
    ("Every team uses the shared logging service. Logging depends on Elasticsearch. If ES goes down, everyone is blind.",
     "(every team, uses, shared logging service) [confidence:high, source:Conversation, weight_hint:0.9]\n(logging service, depends_on, Elasticsearch) [confidence:high, source:Conversation, weight_hint:0.9]\n(Elasticsearch failure, impact, all teams lose logging) [confidence:high, source:Conversation, weight_hint:0.95]"),
    ("The billing system integrates with Stripe for payments, SendGrid for emails, and Segment for analytics. Stripe is the only hard dependency.",
     "(billing system, integrates_with, Stripe) [confidence:high, source:Conversation, weight_hint:0.9]\n(billing system, integrates_with, SendGrid) [confidence:high, source:Conversation, weight_hint:0.9]\n(billing system, integrates_with, Segment) [confidence:high, source:Conversation, weight_hint:0.9]\n(Stripe, is, hard dependency) [confidence:high, source:Conversation, weight_hint:0.9]\n(SendGrid and Segment, are, soft dependencies) [confidence:high, source:Inference, weight_hint:0.85]"),
    
    # More comparisons
    ("REST is simpler but verbose. GraphQL is flexible but complex. gRPC is fast but hard to debug. We use all three.",
     "(REST, pro, simpler) [confidence:high, source:Conversation, weight_hint:0.85]\n(REST, con, verbose) [confidence:high, source:Conversation, weight_hint:0.85]\n(GraphQL, pro, flexible) [confidence:high, source:Conversation, weight_hint:0.85]\n(GraphQL, con, complex) [confidence:high, source:Conversation, weight_hint:0.85]\n(gRPC, pro, fast) [confidence:high, source:Conversation, weight_hint:0.85]\n(gRPC, con, hard to debug) [confidence:high, source:Conversation, weight_hint:0.85]\n(team, uses, all three) [confidence:high, source:Conversation, weight_hint:0.9]"),
    ("Terraform manages infrastructure. Ansible manages configuration. Docker manages packaging. Kubernetes manages orchestration. You need all four.",
     "(Terraform, manages, infrastructure) [confidence:high, source:Conversation, weight_hint:0.9]\n(Ansible, manages, configuration) [confidence:high, source:Conversation, weight_hint:0.9]\n(Docker, manages, packaging) [confidence:high, source:Conversation, weight_hint:0.9]\n(Kubernetes, manages, orchestration) [confidence:high, source:Conversation, weight_hint:0.9]\n(all four tools, recommended_together, true) [confidence:high, source:Conversation, weight_hint:0.85]"),
    
    # Mutual dependencies / circular
    ("Service A needs Service B for auth. Service B needs Service A for user profiles. Circular dependency. Fun.",
     "(Service A, depends_on, Service B for auth) [confidence:high, source:Conversation, weight_hint:0.9]\n(Service B, depends_on, Service A for user profiles) [confidence:high, source:Conversation, weight_hint:0.9]\n(A and B, have, circular dependency) [confidence:high, source:Inference, weight_hint:0.95]\n(circular dependency, assessed_as, problematic) [confidence:high, source:Conversation, weight_hint:0.85]"),
    
    # Complex multi-entity
    ("Marketing generates leads. Sales qualifies them. CS onboards the winners. Engineering builds what CS promises. Product pretends to coordinate.",
     "(Marketing, generates, leads) [confidence:high, source:Conversation, weight_hint:0.9]\n(Sales, qualifies, leads) [confidence:high, source:Conversation, weight_hint:0.9]\n(CS, onboards, qualified leads) [confidence:high, source:Conversation, weight_hint:0.9]\n(Engineering, builds, what CS promises) [confidence:high, source:Conversation, weight_hint:0.85]\n(Product, role, coordination) [confidence:medium, source:Conversation, weight_hint:0.6, note:speaker implies ineffective]"),
]

# Pad with more
more_relational = [
    ("The ORM wraps the database. The repository wraps the ORM. The service wraps the repository. The controller wraps the service. Abstraction lasagna.",
     "(ORM, wraps, database) [confidence:high, source:Conversation, weight_hint:0.9]\n(repository, wraps, ORM) [confidence:high, source:Conversation, weight_hint:0.9]\n(service, wraps, repository) [confidence:high, source:Conversation, weight_hint:0.9]\n(controller, wraps, service) [confidence:high, source:Conversation, weight_hint:0.9]\n(architecture, described_as, too many abstraction layers) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("React renders the UI. Redux manages state. React Query handles server state. Context handles theme. Four different state systems.",
     "(React, handles, UI rendering) [confidence:high, source:Conversation, weight_hint:0.9]\n(Redux, handles, application state) [confidence:high, source:Conversation, weight_hint:0.9]\n(React Query, handles, server state) [confidence:high, source:Conversation, weight_hint:0.9]\n(Context, handles, theme) [confidence:high, source:Conversation, weight_hint:0.9]\n(state management, complexity, 4 different systems) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("Feature teams are cross-functional: 1 PM, 1 designer, 3-5 engineers, 1 QA. Shared across all teams: 1 architect, 2 DevOps, 1 DBA.",
     "(feature team, composition, 1 PM + 1 designer + 3-5 engineers + 1 QA) [confidence:high, source:Conversation, weight_hint:0.9]\n(shared resources, include, 1 architect) [confidence:high, source:Conversation, weight_hint:0.9]\n(shared resources, include, 2 DevOps) [confidence:high, source:Conversation, weight_hint:0.9]\n(shared resources, include, 1 DBA) [confidence:high, source:Conversation, weight_hint:0.9]"),
    ("Load balancer → web servers (3 instances) → app servers (5 instances) → database (primary + 2 replicas).",
     "(load balancer, routes_to, web servers) [confidence:high, source:Conversation, weight_hint:0.9]\n(web servers, instance_count, 3) [confidence:high, source:Conversation, weight_hint:0.9]\n(web servers, forward_to, app servers) [confidence:high, source:Conversation, weight_hint:0.9]\n(app servers, instance_count, 5) [confidence:high, source:Conversation, weight_hint:0.9]\n(app servers, connect_to, database) [confidence:high, source:Conversation, weight_hint:0.9]\n(database, topology, primary + 2 replicas) [confidence:high, source:Conversation, weight_hint:0.9]"),
    ("Grandpa was an engineer. Dad was a doctor. Mom was a teacher. I'm a programmer. My kid wants to be a YouTuber.",
     "(grandpa, profession, engineer) [confidence:high, source:Conversation, weight_hint:0.85]\n(dad, profession, doctor) [confidence:high, source:Conversation, weight_hint:0.85]\n(mom, profession, teacher) [confidence:high, source:Conversation, weight_hint:0.85]\n(speaker, profession, programmer) [confidence:high, source:Conversation, weight_hint:0.9]\n(speaker's child, aspires_to_be, YouTuber) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("Company acquired Startup A for talent, Startup B for technology, and Startup C for market share.",
     "(company, acquired, Startup A) [confidence:high, source:Conversation, weight_hint:0.9]\n(Startup A acquisition, purpose, talent/acqui-hire) [confidence:high, source:Conversation, weight_hint:0.85]\n(company, acquired, Startup B) [confidence:high, source:Conversation, weight_hint:0.9]\n(Startup B acquisition, purpose, technology) [confidence:high, source:Conversation, weight_hint:0.85]\n(company, acquired, Startup C) [confidence:high, source:Conversation, weight_hint:0.9]\n(Startup C acquisition, purpose, market share) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("The bug affects module A which is used by module B and C. Module B is used by the payment flow. Module C is used by the admin panel. So both are impacted.",
     "(bug, affects, module A) [confidence:high, source:Conversation, weight_hint:0.9]\n(module B, depends_on, module A) [confidence:high, source:Conversation, weight_hint:0.9]\n(module C, depends_on, module A) [confidence:high, source:Conversation, weight_hint:0.9]\n(payment flow, uses, module B) [confidence:high, source:Conversation, weight_hint:0.9]\n(admin panel, uses, module C) [confidence:high, source:Conversation, weight_hint:0.9]\n(bug impact, scope, payment flow and admin panel) [confidence:high, source:Inference, weight_hint:0.95]"),
    ("PostgreSQL stores relational data. MongoDB stores documents. Redis stores cache. S3 stores files. Elasticsearch stores search indexes. Five databases, one app.",
     "(PostgreSQL, stores, relational data) [confidence:high, source:Conversation, weight_hint:0.9]\n(MongoDB, stores, documents) [confidence:high, source:Conversation, weight_hint:0.9]\n(Redis, stores, cache) [confidence:high, source:Conversation, weight_hint:0.9]\n(S3, stores, files) [confidence:high, source:Conversation, weight_hint:0.9]\n(Elasticsearch, stores, search indexes) [confidence:high, source:Conversation, weight_hint:0.9]\n(application, uses, 5 data stores) [confidence:high, source:Conversation, weight_hint:0.9]"),
    ("Senior IC track: Engineer → Senior → Staff → Principal → Distinguished. Management track: Lead → Manager → Director → VP → CTO.",
     "(IC track, levels, Engineer → Senior → Staff → Principal → Distinguished) [confidence:high, source:Conversation, weight_hint:0.9]\n(management track, levels, Lead → Manager → Director → VP → CTO) [confidence:high, source:Conversation, weight_hint:0.9]\n(career paths, type, dual track IC/management) [confidence:high, source:Conversation, weight_hint:0.85]"),
    ("The config is loaded by the app, which is deployed by the pipeline, which is triggered by git push, which requires code review, which requires the branch to exist.",
     "(config, loaded_by, app) [confidence:high, source:Conversation, weight_hint:0.9]\n(app, deployed_by, pipeline) [confidence:high, source:Conversation, weight_hint:0.9]\n(pipeline, triggered_by, git push) [confidence:high, source:Conversation, weight_hint:0.9]\n(git push, requires, code review) [confidence:high, source:Conversation, weight_hint:0.9]\n(code review, requires, branch exists) [confidence:high, source:Conversation, weight_hint:0.9]"),
    ("Testing pyramid: lots of unit tests at the base, fewer integration tests in the middle, even fewer E2E tests at the top. We have an inverted pyramid.",
     "(testing pyramid, ideal_base, many unit tests) [confidence:high, source:Conversation, weight_hint:0.9]\n(testing pyramid, ideal_middle, fewer integration tests) [confidence:high, source:Conversation, weight_hint:0.9]\n(testing pyramid, ideal_top, fewest E2E tests) [confidence
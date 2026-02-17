#!/usr/bin/env python3
"""Generate remaining batches and pad existing ones to ~200 each."""
import json, os, random
random.seed(42)
BASE = os.path.expanduser("~/projects/valence-plasmon/data")
total = 0

def write_jsonl(relpath, examples):
    global total
    path = os.path.join(BASE, relpath)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f:
        for ex in examples:
            f.write(json.dumps(ex, ensure_ascii=False) + '\n')
    total += len(examples)
    print(f"  {len(examples):>3} → {relpath}")

def mt(triples):
    parts = []
    for t in triples:
        s,p,o = t[0],t[1],t[2]
        conf = t[3] if len(t)>3 else "high"
        src = t[4] if len(t)>4 else "Conversation"
        wt = t[5] if len(t)>5 else 0.85
        note = t[6] if len(t)>6 else None
        line = f"({s}, {p}, {o}) [confidence:{conf}, source:{src}, weight_hint:{wt}"
        if note: line += f", note:{note}"
        line += "]"
        parts.append(line)
    return "\n".join(parts)

# ═══════════════════════════════════════════════════════════════
# PAD BATCH 8: Add more relational examples  
# ═══════════════════════════════════════════════════════════════
print("=== Padding batch8-relational ===")
b8_extra = []

# Generate relational examples from templates
systems = ["auth","billing","inventory","notifications","search","analytics","messaging","payments","user-service","reporting"]
for i in range(106):
    a = systems[i % len(systems)]
    b = systems[(i+3) % len(systems)]
    c = systems[(i+7) % len(systems)]
    
    templates = [
        (f"{a} service calls {b} service synchronously and {c} asynchronously via queue.",
         [(f"{a}","calls_sync",f"{b}"),(f"{a}","calls_async",f"{c} via queue")]),
        (f"Team Alpha owns {a} and {b}. Team Beta owns {c}. Cross-team PR reviews required.",
         [(f"Team Alpha","owns",f"{a} and {b}"),(f"Team Beta","owns",f"{c}"),("cross-team reviews","required","true")]),
        (f"{a} writes to primary DB. {b} reads from replica. Replication lag affects {c}.",
         [(f"{a}","writes_to","primary DB"),(f"{b}","reads_from","replica"),("replication lag","affects",f"{c}")]),
        (f"When {a} fails, {b} falls back to cached data. {c} returns 503.",
         [(f"{a} failure","causes",f"{b} cache fallback"),(f"{a} failure","causes",f"{c} returns 503")]),
        (f"{a} publishes events. {b} and {c} subscribe. Event schema v2 broke {c}.",
         [(f"{a}","publishes","events"),(f"{b}","subscribes","events"),(f"{c}","subscribes","events"),("schema v2","broke",f"{c}")]),
    ]
    t = templates[i % len(templates)]
    b8_extra.append({"input": f"[DECOMPOSE] {t[0]}", "output": mt(t[1]), "format": "relational", "source_article": "synthetic"})

# Append to existing batch8
path8 = os.path.join(BASE, "decompose/batch8-relational.jsonl")
with open(path8, 'a') as f:
    for ex in b8_extra:
        f.write(json.dumps(ex, ensure_ascii=False) + '\n')
print(f"  Added {len(b8_extra)} to batch8 (now 200)")
total += len(b8_extra)

# ═══════════════════════════════════════════════════════════════
# BATCH 9: Technical Deep (~200)
# ═══════════════════════════════════════════════════════════════
print("\n=== DECOMPOSE BATCH 9: Technical Deep ===")
b9 = []

tech_pairs = [
# API specs
('POST /api/v2/users: body {name, email, role:"admin"|"user"}. Returns 201 or 422.',
 [("POST /api/v2/users","expects","name email role","high","Document",0.95),("success","returns","201 with user","high","Document",0.95),("validation error","returns","422","high","Document",0.95)]),
("/search: params q, limit(10,max100), offset, sort_by. Rate: 100/min/key.",
 [("GET /search","params","q limit offset sort_by","high","Document",0.95),("limit","default","10"),("limit","max","100"),("rate limit","value","100/min/key","high","Document",0.95)]),
("Webhook: event_type + timestamp + data + HMAC-SHA256 in X-Signature header.",
 [("webhook","fields","event_type timestamp data","high","Document",0.95),("auth","method","HMAC-SHA256 in X-Signature","high","Document",0.95)]),
("GET /health: 200 if ok, 503 if degraded. Checks: db, redis, external_api.",
 [("GET /health","healthy","200","high","Document",0.95),("GET /health","degraded","503","high","Document",0.95),("checks","include","db redis external_api")]),
("PUT /api/items/:id is idempotent. PATCH is not. Both require auth bearer token.",
 [("PUT /api/items/:id","property","idempotent","high","Document",0.95),("PATCH /api/items/:id","property","not idempotent","high","Document",0.95),("both","require","auth bearer token","high","Document",0.95)]),
("Pagination: cursor-based via ?after=<id>&limit=25. Response includes next_cursor and has_more.",
 [("pagination","type","cursor-based"),("params","are","after and limit"),("default limit","value","25"),("response","includes","next_cursor has_more")]),
("GraphQL mutation createUser returns UserPayload with user field and userErrors array.",
 [("createUser mutation","returns","UserPayload","high","Document",0.95),("UserPayload","contains","user field + userErrors array","high","Document",0.95)]),
("SSE endpoint /events: streams JSON objects with type, data, id fields. Reconnect via Last-Event-ID header.",
 [("SSE","endpoint","/events"),("event format","fields","type data id"),("reconnection","via","Last-Event-ID header")]),
# Config files
("DATABASE_URL=postgres://user:pass@host:5432/db. REDIS_URL=redis://localhost:6379. LOG_LEVEL=info.",
 [("DATABASE_URL","value","postgres://...host:5432/db","high","Document",0.95),("REDIS_URL","value","redis://localhost:6379","high","Document",0.95),("LOG_LEVEL","value","info")]),
("nginx: upstream has 3 servers weight 5,3,2. Timeout 30s. Keepalive 32.",
 [("nginx upstream","servers","3 with weights 5/3/2","high","Document",0.95),("timeout","value","30s"),("keepalive","value","32")]),
('tsconfig: strict true, target ES2022, module ESNext, paths "@/*"="src/*".',
 [("strict","value","true","high","Document",0.95),("target","value","ES2022","high","Document",0.95),("module","value","ESNext","high","Document",0.95),("paths","alias","@/* = src/*")]),
("docker-compose: web port 3000:3000, depends_on db. db image postgres:16, volume pgdata:/var/lib/postgresql.",
 [("web","port","3000:3000"),("web","depends_on","db"),("db","image","postgres:16"),("db","volume","pgdata:/var/lib/postgresql")]),
(".github/workflows/ci.yml: trigger on push/PR to main. Jobs: lint, test, build. test needs lint.",
 [("CI","triggers","push/PR to main"),("jobs","are","lint test build"),("test","needs","lint")]),
("Kubernetes deployment: 3 replicas, resource limits 256Mi/500m, liveness probe /health every 10s.",
 [("deployment","replicas","3"),("memory limit","value","256Mi"),("CPU limit","value","500m"),("liveness","probe","/health every 10s")]),
("Terraform: provider aws region us-east-1. Backend s3 bucket tfstate. Lock via DynamoDB.",
 [("provider","is","aws us-east-1"),("backend","type","s3 bucket tfstate"),("state lock","via","DynamoDB")]),
# Error messages
("TypeError: Cannot read properties of undefined (reading 'map'). UserList.tsx:47.",
 [("error","type","TypeError"),("error","message","Cannot read undefined.map","high","Observation",0.95),("location","file","UserList.tsx line 47","high","Observation",0.95),("likely cause","is","undefined array","high","Inference",0.9)]),
("FATAL: password auth failed for user 'deploy'. Connection refused 10.0.1.5:5432.",
 [("error","type","auth failure"),("user","name","deploy","high","Observation",0.95),("host","address","10.0.1.5:5432","high","Observation",0.95),("likely cause","is","wrong password or unauthorized","high","Inference",0.9)]),
("OOMKilled: exceeded 512Mi limit. Pod restart count: 47.",
 [("error","type","OOMKilled","high","Observation",0.95),("memory limit","value","512Mi"),("restart count","value","47"),("issue","is","persistent memory overflow","high","Inference",0.9)]),
("ECONNREFUSED 127.0.0.1:3000.",
 [("error","type","ECONNREFUSED","high","Observation",0.95),("target","address","127.0.0.1:3000"),("likely cause","is","app not running or wrong port","high","Inference",0.9)]),
("429 Too Many Requests. Retry-After: 60. X-RateLimit-Remaining: 0.",
 [("error","type","429 rate limited","high","Observation",0.95),("retry_after","seconds","60"),("remaining","count","0")]),
("CORS error: No 'Access-Control-Allow-Origin' header on response from api.example.com.",
 [("error","type","CORS violation","high","Observation",0.95),("missing header","is","Access-Control-Allow-Origin"),("origin","api","api.example.com")]),
("Deadlock detected: transaction 1 waiting for lock held by transaction 2, and vice versa.",
 [("error","type","deadlock","high","Observation",0.95),("txn 1","waiting_for","lock held by txn 2"),("txn 2","waiting_for","lock held by txn 1")]),
("WARN: Connection pool exhausted. 50/50 connections in use. 23 requests queued.",
 [("warning","type","connection pool exhausted","high","Observation",0.95),("pool","usage","50/50"),("queued requests","count","23")]),
("SSL: certificate has expired. Not After: 2024-01-15T00:00:00Z.",
 [("error","type","expired SSL certificate","high","Observation",0.95),("expired_on","date","2024-01-15")]),
("segfault at 0x00007fff in libcrypto.so. Core dumped.",
 [("error","type","segmentation fault","high","Observation",0.95),("address","value","0x00007fff"),("library","is","libcrypto.so"),("core dump","generated","true")]),
# Stack traces
("Error: ENOMEM at Buffer.allocUnsafe > crypto.randomBytes > generateToken > authMiddleware > handleRequest.",
 [("error","type","ENOMEM"),("call stack","path","handleRequest > authMiddleware > generateToken > crypto.randomBytes > Buffer.allocUnsafe"),("root cause","likely","memory exhaustion in token generation","high","Inference",0.85)]),
("java.lang.NullPointerException at UserService.getUser(UserService.java:42) at UserController.show(UserController.java:18).",
 [("error","type","NullPointerException","high","Observation",0.95),("origin","location","UserService.java:42"),("caller","location","UserController.java:18"),("likely cause","is","null user object","high","Inference",0.85)]),
# Git commits
("fix: resolve race condition in payment processing (#1234). Co-authored-by: Alice.",
 [("commit","type","fix"),("commit","description","resolve race condition in payment processing"),("PR","number","#1234"),("co-author","name","Alice")]),
("feat(auth): add OAuth2 PKCE flow for mobile clients. BREAKING: removed implicit grant.",
 [("commit","type","feature"),("scope","is","auth"),("feature","added","OAuth2 PKCE for mobile"),("breaking change","removed","implicit grant")]),
("revert: undo migration to new caching layer (caused 30% latency increase). Reverts abc123.",
 [("commit","type","revert"),("reverted_commit","hash","abc123"),("reason","was","30% latency increase"),("reverted feature","was","new caching layer")]),
("chore: bump dependencies. security: patch CVE-2024-1234 in lodash 4.17.21.",
 [("commit","type","chore + security"),("action","bump","dependencies"),("CVE","id","CVE-2024-1234"),("affected","library","lodash 4.17.21")]),
("refactor: extract PaymentGateway interface. No behavior change. Prep for Stripe > Adyen migration.",
 [("commit","type","refactor"),("extracted","interface","PaymentGateway"),("behavior change","none","true"),("purpose","prep_for","Stripe to Adyen migration")]),
# Architecture decisions
("ADR-007: Use event sourcing for audit trail. Context: regulatory requirement for full history. Rejected alternatives: CDC, trigger-based logging.",
 [("ADR-007","decision","use event sourcing for audit trail"),("context","is","regulatory requirement"),("rejected","alternatives","CDC and trigger-based logging","high","Document",0.9)]),
("Chose PostgreSQL over MongoDB because: ACID compliance needed, team expertise, mature ecosystem. Tradeoff: less flexible schema.",
 [("decision","chose","PostgreSQL over MongoDB"),("reason_1","is","ACID compliance needed"),("reason_2","is","team expertise"),("reason_3","is","mature ecosystem"),("tradeoff","is","less flexible schema")]),
("Moving from monolith to modular monolith first, then extract services. Full microservices too risky for team size.",
 [("migration path","is","monolith > modular monolith > services"),("microservices","risk","too high for team size"),("approach","is","incremental extraction")]),
("Using Redis for caching AND as message broker. Yes we know it's risky. Single point of failure. Planning to split later.",
 [("Redis","role_1","caching"),("Redis","role_2","message broker"),("Redis","risk","single point of failure"),("plan","is","split responsibilities later")]),
("API versioning: URL path (/v1, /v2). Considered header-based but clients couldn't handle it.",
 [("API versioning","method","URL path /v1 /v2"),("rejected","method","header-based"),("rejection reason","was","client incompatibility")]),
("Circuit breaker on all external calls. Open after 5 failures in 30s. Half-open after 60s.",
 [("circuit breaker","scope","all external calls"),("open threshold","value","5 failures in 30s"),("half-open","after","60s")]),
# Deep technical
("Connection pool: min 5, max 50, idle timeout 30s, max lifetime 5min. PgBouncer in transaction mode.",
 [("pool","min","5"),("pool","max","50"),("idle timeout","value","30s"),("max lifetime","value","5 min"),("PgBouncer","mode","transaction")]),
("Index: B-tree on (user_id, created_at DESC). Partial: WHERE deleted_at IS NULL. 40% faster queries.",
 [("index","type","B-tree"),("columns","are","user_id, created_at DESC"),("partial condition","is","deleted_at IS NULL"),("improvement","value","40% faster queries")]),
("Kafka topic: 12 partitions, replication factor 3, retention 7 days, compaction enabled for config topic.",
 [("topic","partitions","12"),("replication","factor","3"),("retention","value","7 days"),("config topic","uses","compaction")]),
("gRPC service: unary RPC for queries, server-streaming for feeds, bidirectional for chat.",
 [("queries","pattern","unary RPC"),("feeds","pattern","server-streaming"),("chat","pattern","bidirectional streaming")]),
("Prometheus scrapes every 15s. Alert if p99 > 500ms for 5min. PagerDuty integration for P1.",
 [("Prometheus","scrape_interval","15s"),("alert","condition","p99 > 500ms for 5min"),("P1 alerts","route_to","PagerDuty")]),
("JWT: RS256, 15min access token, 7d refresh. Stored in httpOnly secure SameSite=Strict cookie.",
 [("JWT","algorithm","RS256"),("access token","TTL","15 minutes"),("refresh token","TTL","7 days"),("storage","method","httpOnly secure SameSite=Strict cookie")]),
("Dockerfile: multi-stage. Stage 1: node:20-slim, npm ci. Stage 2: node:20-alpine, copy dist. Final: 45MB.",
 [("Dockerfile","type","multi-stage"),("stage 1","base","node:20-slim"),("stage 1","action","npm ci"),("stage 2","base","node:20-alpine"),("final image","size","45MB")]),
("Webpack bundle analysis: main 2.1MB, vendor 800KB, chunks avg 50KB. Tree shaking saved 40%.",
 [("main bundle","size","2.1MB"),("vendor bundle","size","800KB"),("chunks","avg_size","50KB"),("tree shaking","savings","40%")]),
("Database migration: add column with DEFAULT, backfill in batches of 1000, add NOT NULL after, add index CONCURRENTLY.",
 [("migration step 1","add column","with DEFAULT"),("migration step 2","backfill","batches of 1000"),("migration step 3","add constraint","NOT NULL"),("migration step 4","add index","CONCURRENTLY")]),
("Load test: 10k concurrent users, 50k RPM steady state. P95 under 200ms. Found bottleneck in serialization at 30k RPM.",
 [("load test","concurrent_users","10k"),("steady state","throughput","50k RPM"),("P95 target","value","under 200ms"),("bottleneck","found_at","30k RPM in serialization")]),
]

# Generate more technical from templates
error_codes = [("400","Bad Request","malformed input"),("401","Unauthorized","missing/invalid token"),("403","Forbidden","insufficient permissions"),("404","Not Found","resource doesn't exist"),("409","Conflict","duplicate/stale resource"),("413","Payload Too Large","exceeds 10MB limit"),("500","Internal Server Error","unhandled exception"),("502","Bad Gateway","upstream service down"),("503","Service Unavailable","at capacity"),("504","Gateway Timeout","upstream took >30s")]
for code, name, desc in error_codes:
    tech_pairs.append((f"API returned {code} {name}: {desc}.",
        [("HTTP response","status",f"{code} {name}","high","Observation",0.95),("meaning","is",desc)]))

configs = [
    ("WORKERS=4. TIMEOUT=120. MAX_BODY=10mb. CORS_ORIGIN=https://app.example.com.",
     [("WORKERS","value","4"),("TIMEOUT","value","120s"),("MAX_BODY","value","10mb"),("CORS_ORIGIN","value","https://app.example.com")]),
    ("Redis: maxmemory 2gb, maxmemory-policy allkeys-lru, appendonly yes, appendfsync everysec.",
     [("maxmemory","value","2gb"),("eviction","policy","allkeys-lru"),("persistence","mode","AOF appendonly"),("fsync","frequency","everysec")]),
    ("Sentry DSN configured. Sample rate 0.1 in prod, 1.0 in staging. Ignore ResizeObserver errors.",
     [("Sentry","configured","true"),("sample rate","prod","0.1"),("sample rate","staging","1.0"),("ignored","errors","ResizeObserver")]),
    (".eslintrc: extends airbnb-typescript. Rules: no-console warn, prefer-const error, max-len 120.",
     [("eslint","extends","airbnb-typescript"),("no-console","level","warn"),("prefer-const","level","error"),("max-len","value","120")]),
    ("Terraform state: encrypted at rest in S3. Lock table in DynamoDB. Workspace per environment.",
     [("state","storage","S3 encrypted"),("lock","via","DynamoDB"),("workspace","strategy","per environment")]),
]
tech_pairs.extend(configs)

# More git commits
commits = [
    ("perf: add database connection pooling. Reduced avg response time 340ms > 45ms.",
     [("commit","type","performance"),("change","added","connection pooling"),("response time","before","340ms"),("response time","after","45ms")]),
    ("fix(search): handle empty query gracefully instead of 500. Returns empty results.",
     [("commit","type","fix"),("scope","is","search"),("issue","was","500 on empty query"),("fix","returns","empty results gracefully")]),
    ("docs: add runbook for database failover procedure. Tested with chaos engineering.",
     [("commit","type","docs"),("added","document","database failover runbook"),("validation","method","chaos engineering")]),
    ("ci: add SAST scanning with Semgrep. Fails build on high severity findings.",
     [("commit","type","CI"),("added","tool","Semgrep SAST"),("policy","is","fail on high severity")]),
    ("feat: implement rate limiting with sliding window. 100 req/min per user. Redis-backed.",
     [("feature","is","rate limiting"),("algorithm","is","sliding window"),("limit","value","100 req/min/user"),("backend","is","Redis")]),
]
tech_pairs.extend(commits)

# Architecture patterns
arch = [
    ("Strangler fig: new requests go to new service, old routes still hit legacy. Gradually migrating.",
     [("pattern","is","strangler fig"),("new requests","go_to","new service"),("old routes","go_to","legacy"),("migration","approach","gradual")]),
    ("CQRS: writes go through command handlers to event store. Reads from denormalized projections.",
     [("writes","via","command handlers > event store"),("reads","from","denormalized projections"),("pattern","is","CQRS")]),
    ("Saga pattern for distributed transactions. Orchestrator coordinates. Compensating actions on failure.",
     [("pattern","is","saga"),("coordination","type","orchestrator"),("failure handling","method","compensating actions")]),
    ("Blue-green deployment: two identical envs. Switch LB between them. Instant rollback.",
     [("deployment","type","blue-green"),("envs","count","two identical"),("switch","via","load balancer"),("rollback","speed","instant")]),
    ("Sidecar pattern: each service pod has envoy proxy. Handles mTLS, retries, circuit breaking.",
     [("pattern","is","sidecar"),("sidecar","is","envoy proxy"),("handles","features","mTLS retries circuit-breaking")]),
]
tech_pairs.extend(arch)

for text, triples in tech_pairs:
    b9.append({"input": f"[DECOMPOSE] {text}", "output": mt(triples), "format": "technical", "source_article": "synthetic"})

write_jsonl("decompose/batch9-technical-deep.jsonl", b9)

# ═══════════════════════════════════════════════════════════════
# COMPOSE BATCH 4: Narrative (~200)
# ═══════════════════════════════════════════════════════════════
print("\n=== COMPOSE BATCH 4: Narrative ===")
c4 = []

# Project status updates
status_examples = [
    ("[COMPOSE] (auth-service, status, on track) [confidence:high]\n[COMPOSE] (auth-service, completed, OAuth2 integration) [confidence:high]\n[COMPOSE] (auth-service, blocked_by, infrastructure team) [confidence:medium]\n[COMPOSE] (auth-service, next_milestone, load testing) [confidence:high]",
     "**Auth Service - Status Update**\nOn track overall. OAuth2 integration is complete. Currently blocked on infrastructure team for the staging environment setup. Next milestone is load testing once infra is unblocked."),
    ("[COMPOSE] (search-feature, completion, 70%) [confidence:high]\n[COMPOSE] (search-feature, risk, elasticsearch cluster sizing) [confidence:medium]\n[COMPOSE] (search-feature, completed_this_sprint, indexing pipeline) [confidence:high]\n[COMPOSE] (search-feature, planned_next, relevance tuning) [confidence:high]",
     "**Search Feature - Sprint Update**\nAt 70% completion. Indexing pipeline was finished this sprint. Next up is relevance tuning. One risk to flag: we need to validate Elasticsearch cluster sizing before we go further—current estimates may be too conservative."),
    ("[COMPOSE] (mobile-app, status, at risk) [confidence:high]\n[COMPOSE] (mobile-app, blocker, iOS 17 API deprecation) [confidence:high]\n[COMPOSE] (mobile-app, team_capacity, down 1 engineer) [confidence:high]\n[COMPOSE] (mobile-app, mitigation, hired contractor) [confidence:medium]",
     "**Mobile App - Status: AT RISK**\nTwo issues impacting delivery. First, iOS 17 deprecated an API we depend on—workaround in progress. Second, we're down one engineer. Mitigation: brought on a contractor, though they're still ramping up."),
]

# Meeting summaries
meeting_examples = [
    ("[COMPOSE] (team, decided, migrate to PostgreSQL 16) [confidence:high]\n[COMPOSE] (migration, timeline, next quarter) [confidence:high]\n[COMPOSE] (Sarah, will_lead, migration effort) [confidence:high]\n[COMPOSE] (risk, identified, extension compatibility) [confidence:medium]\n[COMPOSE] (action_item, test extensions, by end of month) [confidence:high]",
     "**Meeting Summary - Database Migration**\nDecision: We'll migrate to PostgreSQL 16 next quarter. Sarah will lead the effort. Key risk identified: some extensions may have compatibility issues with PG16. Action item: test all extensions against PG16 by end of month."),
    ("[COMPOSE] (hiring, approved, 2 backend engineers) [confidence:high]\n[COMPOSE] (hiring, timeline, start interviews next week) [confidence:high]\n[COMPOSE] (budget, status, approved by finance) [confidence:high]\n[COMPOSE] (Marcus, preference, 1 senior + 1 mid-level) [confidence:high]\n[COMPOSE] (JD, owner, recruiter team) [confidence:high]",
     "**Hiring Meeting Summary**\nBudget approved for 2 backend engineers. Marcus wants one senior and one mid-level. Recruiter team will finalize JDs this week, interviews start next week. Finance has signed off on the budget."),
]

# Changelog entries
changelog_examples = [
    ("[COMPOSE] (v2.5.0, added, batch API endpoint) [confidence:high]\n[COMPOSE] (v2.5.0, fixed, memory leak in websocket handler) [confidence:high]\n[COMPOSE] (v2.5.0, deprecated, /api/v1/users endpoint) [confidence:high]\n[COMPOSE] (v2.5.0, improved, query performance 3x) [confidence:high]\n[COMPOSE] (v2.5.0, security, patched CVE-2024-1234) [confidence:high]",
     "## v2.5.0\n\n### Added\n- Batch API endpoint for bulk operations\n\n### Fixed\n- Memory leak in websocket handler that caused gradual degradation\n\n### Improved\n- Query performance improved 3x through index optimization\n\n### Deprecated\n- `/api/v1/users` endpoint (use `/api/v2/users` instead)\n\n### Security\n- Patched CVE-2024-1234"),
    ("[COMPOSE] (v3.0.0, breaking, removed legacy auth endpoints) [confidence:high]\n[COMPOSE] (v3.0.0, added, OAuth2 PKCE flow) [confidence:high]\n[COMPOSE] (v3.0.0, migration, run migrate-auth-tokens script) [confidence:high]\n[COMPOSE] (v3.0.0, changed, default pagination from offset to cursor) [confidence:high]",
     "## v3.0.0 ⚠️ BREAKING\n\n### Breaking Changes\n- Removed legacy auth endpoints (`/auth/login`, `/auth/register`)\n- Default pagination changed from offset to cursor-based\n\n### Added\n- OAuth2 PKCE flow for mobile and SPA clients\n\n### Migration\n- Run `migrate-auth-tokens` script before upgrading"),
]

# Incident reports
incident_examples = [
    ("[COMPOSE] (incident, severity, P1) [confidence:high]\n[COMPOSE] (incident, duration, 2 hours 15 minutes) [confidence:high]\n[COMPOSE] (incident, impact, 30% of API requests failing) [confidence:high]\n[COMPOSE] (root_cause, was, connection pool exhaustion) [confidence:high]\n[COMPOSE] (trigger, was, traffic spike from marketing campaign) [confidence:high]\n[COMPOSE] (fix, was, increased pool size + added circuit breaker) [confidence:high]\n[COMPOSE] (followup, needed, implement auto-scaling) [confidence:medium]",
     "**Incident Report - P1**\n\n**Duration:** 2 hours 15 minutes\n**Impact:** 30% of API requests failing with 503 errors\n\n**Root Cause:** Connection pool exhaustion triggered by unexpected traffic spike from a marketing campaign launch.\n\n**Resolution:** Increased connection pool size from 20 to 50 and added circuit breaker on the database connection layer.\n\n**Follow-up Actions:**\n- Implement auto-scaling for database connections\n- Add alerting for connection pool utilization > 80%\n- Coordinate with marketing on campaign launch timing"),
    ("[COMPOSE] (incident, severity, P2) [confidence:high]\n[COMPOSE] (incident, started, 3:47am UTC) [confidence:high]\n[COMPOSE] (incident, detected_by, automated monitoring) [confidence:high]\n[COMPOSE] (root_cause, was, expired SSL certificate) [confidence:high]\n[COMPOSE] (impact, affected, all HTTPS traffic) [confidence:high]\n[COMPOSE] (MTTR, was, 23 minutes) [confidence:high]",
     "**Incident Report - P2**\n\n**Timeline:** Started 3:47am UTC, detected by automated monitoring, resolved in 23 minutes.\n**Impact:** All HTTPS traffic affected—users saw certificate warnings.\n**Root Cause:** SSL certificate expired. Auto-renewal failed silently due to DNS validation issue.\n**Resolution:** Manually renewed certificate. Fixed DNS validation for auto-renewal.\n**Lessons Learned:** Add certificate expiry monitoring with 30-day warning threshold."),
]

c4.extend([{"input": inp, "output": out, "scale": "narrative", "source_nodes": []} for inp, out in status_examples])
c4.extend([{"input": inp, "output": out, "scale": "narrative", "source_nodes": []} for inp, out in meeting_examples])
c4.extend([{"input": inp, "output": out, "scale": "narrative", "source_nodes": []} for inp, out in changelog_examples])
c4.extend([{"input": inp, "output": out, "scale": "narrative", "source_nodes": []} for inp, out in incident_examples])

# Generate more from templates
status_templates = [
    ("project_name", "status_val", "completed_item", "next_item", "risk_item"),
]
projects = ["payment-gateway","user-dashboard","notification-service","analytics-pipeline","search-v2",
            "mobile-redesign","api-gateway","data-migration","ci-cd-upgrade","security-audit",
            "onboarding-flow","reporting-engine","cache-layer","rate-limiter","monitoring-stack"]
statuses = ["on track","at risk","behind schedule","ahead of schedule","blocked"]
completed_items = ["API integration","database schema","unit tests","UI wireframes","load testing",
                   "security review","documentation","code review","staging deploy","performance optimization",
                   "error handling","logging setup","monitoring alerts","data migration","rollback plan"]
next_items = ["integration testing","UAT","production deploy","performance tuning","documentation",
              "security scan","load testing","code cleanup","feature flags","A/B test setup"]
risks = ["third-party API instability","team capacity","scope creep","dependency update","deadline pressure",
         "unclear requirements","infrastructure costs","data quality","compliance review","vendor lock-in"]

for i in range(50):
    proj = projects[i % len(projects)]
    stat = statuses[i % len(statuses)]
    comp = completed_items[i % len(completed_items)]
    nxt = next_items[i % len(next_items)]
    risk = risks[i % len(risks)]
    
    inp = f"[COMPOSE] ({proj}, status, {stat}) [confidence:high]\n[COMPOSE] ({proj}, completed, {comp}) [confidence:high]\n[COMPOSE] ({proj}, next, {nxt}) [confidence:high]\n[COMPOSE] ({proj}, risk, {risk}) [confidence:medium]"
    out = f"**{proj.replace('-',' ').title()} - Status: {stat.upper()}**\n{comp.replace('-',' ').title()} is complete. Next up: {nxt}. Risk to watch: {risk}."
    c4.append({"input": inp, "output": out, "scale": "narrative", "source_nodes": []})

# Generate changelog variants
versions = ["1.0.1","1.1.0","1.2.0","2.0.0-beta","2.0.0","2.1.0","2.2.0","3.0.0-rc1","3.0.0","3.1.0"]
added_features = ["dark mode","export to CSV","bulk delete","real-time notifications","two-factor auth",
                  "API rate limiting","webhook support","custom dashboards","SSO integration","audit logging"]
fixed_bugs = ["login timeout issue","memory leak in worker","incorrect pagination count","timezone display bug",
              "race condition in checkout","stale cache invalidation","broken email templates","CSV encoding issue"]

for i in range(40):
    ver = versions[i % len(versions)]
    feat = added_features[i % len(added_features)]
    fix = fixed_bugs[i % len(fixed_bugs)]
    
    inp = f"[COMPOSE] ({ver}, added, {feat}) [confidence:high]\n[COMPOSE] ({ver}, fixed, {fix}) [confidence:high]"
    out = f"## {ver}\n\n### Added\n- {feat.title()}\n\n### Fixed\n- {fix.replace('-',' ').capitalize()}"
    c4.append({"input": inp, "output": out, "scale": "changelog", "source_nodes": []})

# Generate meeting summaries
decisions = ["adopt TypeScript","switch to Postgres","implement feature flags","hire 2 engineers",
             "deprecate v1 API","move to Kubernetes","add monitoring","rewrite auth service",
             "switch CI to GitHub Actions","implement caching layer"]
owners = ["Alice","Bob","Sarah","Marcus","Elena","James","Priya","David","Chen","Maria"]
timelines_m = ["next sprint","end of quarter","next month","Q3","by December","ASAP","after hiring","when ready"]

for i in range(40):
    dec = decisions[i % len(decisions)]
    own = owners[i % len(owners)]
    tl = timelines_m[i % len(timelines_m)]
    
    inp = f"[COMPOSE] (team, decided, {dec}) [confidence:high]\n[COMPOSE] ({own}, will_own, implementation) [confidence:high]\n[COMPOSE] (timeline, target, {tl}) [confidence:high]"
    out = f"**Meeting Summary**\nDecision: {dec}. {own} will own the implementation, targeting {tl}."
    c4.append({"input": inp, "output": out, "scale": "meeting", "source_nodes": []})

# Generate incident reports
severities = ["P1","P2","P3"]
durations_i = ["15 minutes","45 minutes","2 hours","4 hours","6 hours"]
causes = ["DNS misconfiguration","memory leak","expired certificate","bad deploy","database deadlock",
          "connection pool exhaustion","disk full","config change","dependency failure","network partition"]
impacts = ["100% downtime","50% error rate","degraded performance","data inconsistency","partial outage"]

for i in range(25):
    sev = severities[i % len(severities)]
    dur = durations_i[i % len(durations_i)]
    cause = causes[i % len(causes)]
    impact = impacts[i % len(impacts)]
    
    inp = f"[COMPOSE] (incident, severity, {sev}) [confidence:high]\n[COMPOSE] (incident, duration, {dur}) [confidence:high]\n[COMPOSE] (root_cause, was, {cause}) [confidence:high]\n[COMPOSE] (impact, was, {impact}) [confidence:high]"
    out = f"**Incident Report - {sev}**\nDuration: {dur}. Impact: {impact}. Root cause: {cause}. Resolution applied and monitoring in place."
    c4.append({"input": inp, "output": out, "scale": "incident", "source_nodes": []})

write_jsonl("compose/batch4-narrative.jsonl", c4)

# ═══════════════════════════════════════════════════════════════
# COMPOSE BATCH 5: Conversational (~200)
# ═══════════════════════════════════════════════════════════════
print("\n=== COMPOSE BATCH 5: Conversational ===")
c5 = []

conv_examples = [
    ("[COMPOSE] (Redis, is_used_for, caching) [confidence:high]\n[COMPOSE] (Redis, stores, session data) [confidence:high]\n[COMPOSE] (Redis, is_a, in-memory database) [confidence:high]",
     "So basically Redis is like a super-fast sticky note system for our app. It keeps stuff in memory so we don't have to hit the main database every time. We use it for caching and storing session data—like remembering who's logged in."),
    ("[COMPOSE] (deployment, failed, last night) [confidence:high]\n[COMPOSE] (cause, was, database migration) [confidence:high]\n[COMPOSE] (rollback, completed, successfully) [confidence:high]\n[COMPOSE] (fix, planned_for, tomorrow) [confidence:high]",
     "Hey team, heads up—last night's deploy didn't go through. The database migration hit an issue. We rolled back successfully so everything's working fine now. Planning to fix and redeploy tomorrow."),
    ("[COMPOSE] (API, rate_limited_to, 100 req/min) [confidence:high]\n[COMPOSE] (rate_limit, applies_per, API key) [confidence:high]\n[COMPOSE] (exceeding, returns, 429 error) [confidence:high]",
     "Quick note: our API has a rate limit of 100 requests per minute per API key. If you go over that, you'll get a 429 error. Just add some backoff logic and you'll be fine 👍"),
    ("[COMPOSE] (Kubernetes, manages, container orchestration) [confidence:high]\n[COMPOSE] (Kubernetes, handles, scaling) [confidence:high]\n[COMPOSE] (Kubernetes, handles, self-healing) [confidence:high]",
     "Think of Kubernetes like a really smart traffic controller for our servers. It decides how many copies of our app to run, and if one crashes, it automatically spins up a replacement. Pretty neat for keeping things running smoothly."),
    ("[COMPOSE] (test coverage, currently, 45%) [confidence:high]\n[COMPOSE] (target, is, 80%) [confidence:high]\n[COMPOSE] (main gaps, in, integration tests) [confidence:high]",
     "So our test coverage is sitting at 45% right now and we're aiming for 80%. The biggest gap is integration tests—unit tests are decent but we barely test how things work together. Something to prioritize next sprint."),
]

for inp, out in conv_examples:
    c5.append({"input": inp, "output": out, "scale": "conversational", "source_nodes": []})

# Slack message style
slack_examples = [
    ("[COMPOSE] (deploy, status, successful) [confidence:high]\n[COMPOSE] (version, is, v2.4.1) [confidence:high]\n[COMPOSE] (changes, include, bug fixes only) [confidence:high]",
     "🚀 v2.4.1 deployed to prod. Bug fixes only, no new features. All green."),
    ("[COMPOSE] (CI, status, broken) [confidence:high]\n[COMPOSE] (cause, is, flaky test in auth module) [confidence:medium]\n[COMPOSE] (workaround, is, rerun the pipeline) [confidence:high]",
     "⚠️ CI is red again — looks like the flaky auth test. Just rerun the pipeline, it usually passes second time. Will fix the test properly this sprint."),
    ("[COMPOSE] (standup, cancelled, today) [confidence:high]\n[COMPOSE] (reason, is, half the team is OOO) [confidence:high]\n[COMPOSE] (alternative, post updates in thread) [confidence:high]",
     "No standup today — half the team is out. Drop your updates in this thread instead 🧵"),
    ("[COMPOSE] (PR #234, needs, review) [confidence:high]\n[COMPOSE] (PR #234, changes, auth middleware) [confidence:high]\n[COMPOSE] (PR #234, size, small ~50 lines) [confidence:high]",
     "Can someone review PR #234? Small change (~50 lines) to the auth middleware. Should be quick 🙏"),
]

for inp, out in slack_examples:
    c5.append({"input": inp, "output": out, "scale": "slack", "source_nodes": []})

# Non-technical explanations
nontechnical = [
    ("[COMPOSE] (database, is_like, filing cabinet) [confidence:high]\n[COMPOSE] (database, stores, all user information) [confidence:high]\n[COMPOSE] (database, backup, runs every night) [confidence:high]",
     "Our database is basically a giant filing cabinet that holds all the user information. Every night we make a copy of everything just in case, like photocopying all the files and putting them in a safe."),
    ("[COMPOSE] (API, connects, our app to other services) [confidence:high]\n[COMPOSE] (API, is_like, waiter in restaurant) [confidence:high]\n[COMPOSE] (API, takes, requests and returns responses) [confidence:high]",
     "An API is like a waiter at a restaurant. You (the app) tell the waiter what you want, the waiter goes to the kitchen (the server), and brings back your food (the data). It's just the middleman that lets different systems talk to each other."),
    ("[COMPOSE] (cache, makes_things, faster) [confidence:high]\n[COMPOSE] (cache, is_like, keeping frequently used items on your desk) [confidence:high]\n[COMPOSE] (cache, downside, can become stale) [confidence:medium]",
     "Caching is like keeping your most-used files on your desk instead of walking to the filing cabinet every time. Way faster! The catch is sometimes the desk copy gets outdated if someone updates the cabinet version—that's what we call 'stale cache'."),
]

for inp, out in nontechnical:
    c5.append({"input": inp, "output": out, "scale": "nontechnical", "source_nodes": []})

# Generate more conversational from templates
topics = [
    ("microservice","a small independent app that does one thing"),
    ("load balancer","a traffic cop that distributes requests evenly"),
    ("CI/CD pipeline","an automated assembly line for our code"),
    ("feature flag","an on/off switch for features we can flip without deploying"),
    ("Docker container","a sealed box that contains everything an app needs to run"),
    ("SSL certificate","a digital ID card that proves our website is legit"),
    ("DNS","the phonebook of the internet—turns names into addresses"),
    ("webhook","a doorbell that rings when something happens in another system"),
    ("environment variable","a secret note the app reads at startup"),
    ("middleware","a bouncer that checks every request before letting it through"),
]

for topic, explanation in topics:
    inp = f"[COMPOSE] ({topic}, is_a, technical concept) [confidence:high]\n[COMPOSE] ({topic}, analogy, {explanation}) [confidence:high]"
    out = f"So a {topic} is basically {explanation}. Nothing too scary—it's a pretty standard thing in our stack."
    c5.append({"input": inp, "output": out, "scale": "conversational", "source_nodes": []})

# Generate Slack-style messages
slack_patterns = [
    ("merged PR #{n} for {feat}. Should be in next deploy.", "🎉"),
    ("heads up: {feat} is being deprecated. Switch to {alt} by {date}.", "📢"),
    ("anyone seen issues with {feat}? Getting weird errors in {env}.", "🤔"),
    ("out of office {date}. {person} covering for me.", "🏖️"),
    ("{feat} is now live in prod! Try it out and let me know.", "🚀"),
    ("quick PSA: {feat} config changed. Update your local .env file.", "⚙️"),
    ("retro action items from today: {item1}, {item2}. Owners in doc.", "📝"),
    ("security scan found {n} vulnerabilities. {severity}. Details in #{channel}.", "🔒"),
]
features = ["search","auth","billing","notifications","dashboard","API","mobile","analytics"]
envs = ["staging","production","dev","QA"]
people = ["Alice","Bob","Sarah","Marcus","Elena"]
dates = ["next Friday","end of month","Q3","March 15","next sprint"]

for i in range(120):
    pat = slack_patterns[i % len(slack_patterns)]
    emoji = pat[1]
    feat = features[i % len(features)]
    env = envs[i % len(envs)]
    person = people[i % len(people)]
    date = dates[i % len(dates)]
    n = str((i % 50) + 100)
    
    inp_triples = f"[COMPOSE] (message_type, is, {['merge','deprecation','question','ooo','launch','config','retro','security'][i%8]}) [confidence:high]\n[COMPOSE] (topic, is, {feat}) [confidence:high]"
    
    templates_out = [
        f"{emoji} Merged PR #{n} for {feat}. Should be in next deploy.",
        f"{emoji} Heads up: {feat} is being deprecated. Please migrate by {date}.",
        f"{emoji} Anyone seeing issues with {feat}? Getting errors in {env}.",
        f"{emoji} OOO {date}. {person} covering for me on {feat}.",
        f"{emoji} {feat.title()} is live in prod! Give it a try.",
        f"{emoji} PSA: {feat} config changed. Update your .env.",
        f"{emoji} Retro items: improve {feat} testing, document {feat} API. Owners assigned.",
        f"{emoji} Security scan found issues in {feat}. {person} is on it.",
    ]
    out = templates_out[i % len(templates_out)]
    c5.append({"input": inp_triples, "output": out, "scale": "slack", "source_nodes": []})

write_jsonl("compose/batch5-conversational.jsonl", c5)

# ═══════════════════════════════════════════════════════════════
# QUERY BATCH 4: Temporal (~200)
# ═══════════════════════════════════════════════════════════════
print("\n=== QUERY BATCH 4: Temporal ===")
q4 = []

temporal_queries = [
    ("[QUERY] What changed since last deploy?",
     '{"operations": [{"type": "temporal_range", "query": "deploy", "since": "last_deploy", "predicates": ["changed", "added", "removed", "updated"]}, {"type": "context_assembly", "scope": "changes_since", "max_triples": 30}]}',
     "temporal_range", ["deploy", "changes", "recent"]),
    ("[QUERY] What was the state of the auth service on January 15?",
     '{"operations": [{"type": "find_node", "query": "auth service"}, {"type": "temporal_snapshot", "node": "auth service", "date": "January 15"}, {"type": "context_assembly", "nodes": ["auth service"], "valid_at": "2024-01-15", "max_triples": 30}]}',
     "point_in_time", ["auth service"]),
    ("[QUERY] What's the history of our database choices?",
     '{"operations": [{"type": "find_node", "query": "database"}, {"type": "temporal_chain", "node": "database", "predicates": ["uses", "migrated_from", "migrated_to", "chose", "replaced"]}, {"type": "context_assembly", "nodes": ["database"], "scope": "history", "max_triples": 40}]}',
     "history", ["database", "PostgreSQL", "MySQL", "migration"]),
    ("[QUERY] When did we switch from REST to GraphQL?",
     '{"operations": [{"type": "find_node", "query": "GraphQL"}, {"type": "find_node", "query": "REST"}, {"type": "temporal_relation", "from": "REST", "to": "GraphQL", "predicates": ["switched_to", "migrated_to", "replaced_by"]}]}',
     "temporal_relation", ["REST", "GraphQL", "migration"]),
    ("[QUERY] What's been our uptime trend over the last 6 months?",
     '{"operations": [{"type": "find_node", "query": "uptime"}, {"type": "temporal_series", "node": "uptime", "range": "6 months", "granularity": "monthly"}, {"type": "context_assembly", "nodes": ["uptime", "SLA"], "scope": "trend", "max_triples": 30}]}',
     "trend", ["uptime", "SLA", "availability"]),
    ("[QUERY] What decisions were made in last week's architecture review?",
     '{"operations": [{"type": "temporal_range", "query": "architecture review", "since": "1 week ago", "predicates": ["decided", "chose", "rejected", "approved"]}, {"type": "context_assembly", "scope": "decisions", "max_triples": 20}]}',
     "temporal_range", ["architecture", "decisions"]),
    ("[QUERY] How has team size changed over time?",
     '{"operations": [{"type": "find_node", "query": "team size"}, {"type": "temporal_series", "node": "team size", "predicates": ["was", "grew_to", "is"]}, {"type": "context_assembly", "nodes": ["team", "hiring"], "scope": "history"}]}',
     "history", ["team", "hiring", "growth"]),
    ("[QUERY] What version of Node were we running 6 months ago?",
     '{"operations": [{"type": "find_node", "query": "Node.js"}, {"type": "temporal_snapshot", "node": "Node.js", "date": "6 months ago"}, {"type": "context_assembly", "nodes": ["Node.js"], "valid_at": "6_months_ago", "max_triples": 15}]}',
     "point_in_time", ["Node.js", "version"]),
]

for inp, out, qtype, nodes in temporal_queries:
    q4.append({"input": inp, "output": out, "type": qtype, "expected_answer_nodes": nodes})

# Generate more temporal queries from templates
query_templates = [
    ("What changed in {system} since {timeframe}?", "temporal_range", 
     '{{"operations": [{{"type": "temporal_range", "query": "{system}", "since": "{timeframe}", "predicates": ["changed", "updated", "added"]}}]}}'),
    ("What was the state of {system} on {date}?", "point_in_time",
     '{{"operations": [{{"type": "find_node", "query": "{system}"}}, {{"type": "temporal_snapshot", "node": "{system}", "date": "{date}"}}]}}'),
    ("Show me the history of {system}", "history",
     '{{"operations": [{{"type": "find_node", "query": "{system}"}}, {{"type": "temporal_chain", "node": "{system}", "scope": "full_history"}}]}}'),
    ("When did {system} last change?", "temporal_relation",
     '{{"operations": [{{"type": "find_node", "query": "{system}"}}, {{"type": "temporal_latest", "node": "{system}", "predicates": ["changed", "updated", "deployed"]}}]}}'),
    ("What happened to {system} between {date} and {date2}?", "temporal_range",
     '{{"operations": [{{"type": "find_node", "query": "{system}"}}, {{"type": "temporal_range", "node": "{system}", "from": "{date}", "to": "{date2}"}}]}}'),
    ("How has {metric} trended since {timeframe}?", "trend",
     '{{"operations": [{{"type": "find_node", "query": "{metric}"}}, {{"type": "temporal_series", "node": "{metric}", "since": "{timeframe}"}}]}}'),
]

systems_q = ["auth service","payment system","API gateway","search index","user database","notification service",
            "CI pipeline","monitoring stack","cache layer","load balancer","feature flags","deployment pipeline",
            "test suite","logging system","security policies","infrastructure costs","team structure",
            "tech stack","dependencies","architecture","API versions","error rates","performance metrics"]
timeframes = ["last deploy","last week","last sprint","last month","last quarter","yesterday","beginning of year"]
dates_q = ["January 1","March 15","last Monday","two weeks ago","Q3","beginning of quarter"]
dates2_q = ["today","now","last Friday","end of month","yesterday"]
metrics_q = ["latency","error rate","throughput","cost","team velocity","deployment frequency","test coverage","uptime"]

for i in range(192):
    tmpl = query_templates[i % len(query_templates)]
    sys = systems_q[i % len(systems_q)]
    tf = timeframes[i % len(timeframes)]
    dt = dates_q[i % len(dates_q)]
    dt2 = dates2_q[i % len(dates2_q)]
    met = metrics_q[i % len(metrics_q)]
    
    text = tmpl[0].format(system=sys, timeframe=tf, date=dt, date2=dt2, metric=met)
    output = tmpl[2].format(system=sys, timeframe=tf, date=dt, date2=dt2, metric=met)
    
    q4.append({"input": f"[QUERY] {text}", "output": output, "type": tmpl[1], "expected_answer_nodes": [sys.split()[0]]})

write_jsonl("query/batch4-temporal.jsonl", q4)

# ═══════════════════════════════════════════════════════════════
# QUERY BATCH 5: Reasoning (~200)
# ═══════════════════════════════════════════════════════════════
print("\n=== QUERY BATCH 5: Reasoning ===")
q5 = []

reasoning_queries = [
    ("[QUERY] Why did the deploy fail yesterday?",
     '{"operations": [{"type": "find_node", "query": "deploy failure"}, {"type": "causal_chain", "node": "deploy failure", "direction": "backward", "predicates": ["caused_by", "blocked_by", "failed_because"]}, {"type": "context_assembly", "scope": "root_cause", "max_triples": 30}]}',
     "causal", ["deploy", "failure", "root cause"]),
    ("[QUERY] What's the connection between the auth service and the payment system?",
     '{"operations": [{"type": "find_node", "query": "auth service"}, {"type": "find_node", "query": "payment system"}, {"type": "path_between", "from": "auth service", "to": "payment system", "max_hops": 4}, {"type": "context_assembly", "nodes": ["auth service", "payment system"], "scope": "connections"}]}',
     "connection", ["auth service", "payment system"]),
    ("[QUERY] What would break if we removed Redis?",
     '{"operations": [{"type": "find_node", "query": "Redis"}, {"type": "impact_analysis", "node": "Redis", "action": "remove", "predicates": ["depends_on", "uses", "requires"]}, {"type": "context_assembly", "nodes": ["Redis"], "scope": "dependents", "max_triples": 40}]}',
     "impact", ["Redis", "cache", "session", "dependencies"]),
    ("[QUERY] Why is the API so slow?",
     '{"operations": [{"type": "find_node", "query": "API performance"}, {"type": "causal_chain", "node": "API performance", "direction": "backward", "predicates": ["caused_by", "bottleneck_in", "affected_by"]}, {"type": "context_assembly", "scope": "performance", "max_triples": 30}]}',
     "causal", ["API", "performance", "latency"]),
    ("[QUERY] How does a user request flow from frontend to database?",
     '{"operations": [{"type": "find_node", "query": "frontend"}, {"type": "find_node", "query": "database"}, {"type": "path_between", "from": "frontend", "to": "database", "predicates": ["calls", "routes_to", "queries"]}, {"type": "context_assembly", "scope": "request_flow"}]}',
     "path", ["frontend", "API", "service", "database"]),
    ("[QUERY] What would happen if we upgraded to Python 3.12?",
     '{"operations": [{"type": "find_node", "query": "Python"}, {"type": "find_node", "query": "Python 3.12"}, {"type": "impact_analysis", "node": "Python", "action": "upgrade_to_3.12"}, {"type": "context_assembly", "nodes": ["Python", "dependencies", "compatibility"], "scope": "impact"}]}',
     "impact", ["Python", "compatibility", "dependencies"]),
    ("[QUERY] Why do we keep having outages on Fridays?",
     '{"operations": [{"type": "find_node", "query": "outages"}, {"type": "pattern_analysis", "node": "outages", "dimension": "temporal", "filter": "Friday"}, {"type": "causal_chain", "node": "Friday outages", "direction": "backward"}, {"type": "context_assembly", "scope": "pattern", "max_triples": 30}]}',
     "pattern", ["outages", "Friday", "deploy"]),
    ("[QUERY] What's the blast radius of a database failure?",
     '{"operations": [{"type": "find_node", "query": "database"}, {"type": "impact_analysis", "node": "database", "action": "failure", "predicates": ["depends_on", "requires", "uses"]}, {"type": "context_assembly", "nodes": ["database"], "scope": "blast_radius", "max_triples": 50}]}',
     "impact", ["database", "services", "availability"]),
]

for inp, out, qtype, nodes in reasoning_queries:
    q5.append({"input": inp, "output": out, "type": qtype, "expected_answer_nodes": nodes})

# Generate more reasoning queries
reason_templates = [
    ("Why did {event} happen?", "causal",
     '{{"operations": [{{"type": "find_node", "query": "{event}"}}, {{"type": "causal_chain", "node": "{event}", "direction": "backward"}}]}}'),
    ("What's the connection between {a} and {b}?", "connection",
     '{{"operations": [{{"type": "find_node", "query": "{a}"}}, {{"type": "find_node", "query": "{b}"}}, {{"type": "path_between", "from": "{a}", "to": "{b}", "max_hops": 4}}]}}'),
    ("What would break if we changed {system}?", "impact",
     '{{"operations": [{{"type": "find_node", "query": "{system}"}}, {{"type": "impact_analysis", "node": "{system}", "action": "change"}}]}}'),
    ("What depends on {system}?", "dependency",
     '{{"operations": [{{"type": "find_node", "query": "{system}"}}, {{"type": "reverse_traverse", "node": "{system}", "predicates": ["depends_on", "requires", "uses"]}}]}}'),
    ("How does {process} work end to end?", "path",
     '{{"operations": [{{"type": "find_node", "query": "{process}"}}, {{"type": "forward_traverse", "node": "{process}", "predicates": ["calls", "triggers", "leads_to"]}}]}}'),
    ("What caused the {problem} and how was it fixed?", "causal",
     '{{"operations": [{{"type": "find_node", "query": "{problem}"}}, {{"type": "causal_chain", "node": "{problem}", "direction": "both"}}]}}'),
    ("If {system} goes down, what's affected?", "impact",
     '{{"operations": [{{"type": "find_node", "query": "{system}"}}, {{"type": "impact_analysis", "node": "{system}", "action": "failure", "scope": "blast_radius"}}]}}'),
    ("Why is {metric} {direction}?", "causal",
     '{{"operations": [{{"type": "find_node", "query": "{metric}"}}, {{"type": "causal_chain", "node": "{metric}", "predicates": ["affected_by", "caused_by", "correlated_with"]}}]}}'),
]

events = ["the latency spike","the deploy failure","the data loss","the outage","the regression",
          "the test failures","the memory leak","the performance degradation","the security incident"]
systems_r = ["Redis","PostgreSQL","the API gateway","Kubernetes","the auth service","Elasticsearch",
            "the message queue","the CDN","the monitoring stack","S3","the load balancer"]
processes = ["user authentication","payment processing","search indexing","data pipeline","deployment",
             "incident response","feature flagging","log aggregation","alert routing"]
problems = ["outage last Tuesday","slow query issue","memory leak","connection timeout","data corruption"]
metrics_r = ["latency","error rate","throughput","memory usage","CPU utilization","disk usage","response time"]
directions = ["increasing","decreasing","spiking","unstable","trending up"]
entities_a = ["auth service","billing","frontend","mobile app","search","analytics","notifications"]
entities_b = ["database","cache","message queue","monitoring","logging","CI/CD","infrastructure"]

for i in range(192):
    tmpl = reason_templates[i % len(reason_templates)]
    ev = events[i % len(events)]
    sys = systems_r[i % len(systems_r)]
    proc = processes[i % len(processes)]
    prob = problems[i % len(problems)]
    met = metrics_r[i % len(metrics_r)]
    dr = directions[i % len(directions)]
    a = entities_a[i % len(entities_a)]
    b = entities_b[i % len(entities_b)]
    
    text = tmpl[0].format(event=ev, system=sys, process=proc, problem=prob, metric=met, direction=dr, a=a, b=b)
    output = tmpl[2].format(event=ev, system=sys, process=proc, problem=prob, metric=met, direction=dr, a=a, b=b)
    
    q5.append({"input": f"[QUERY] {text}", "output": output, "type": tmpl[1], "expected_answer_nodes": [sys.split()[-1] if ' ' in sys else sys]})

write_jsonl("query/batch5-reasoning.jsonl", q5)

print(f"\n{'='*50}")
print(f"Total new examples generated: {total}")

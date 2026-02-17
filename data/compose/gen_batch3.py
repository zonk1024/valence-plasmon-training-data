#!/usr/bin/env python3
"""Generate batch3-formats.jsonl — COMPOSE training data for output formats."""

import json
import random
import urllib.request

random.seed(42)

# Fetch all triples
with urllib.request.urlopen("http://localhost:8421/triples") as resp:
    all_triples = json.loads(resp.read())["triples"]

# Parse into clean format
def parse_triple(t):
    return {
        "s": t["subject"]["value"],
        "p": t["predicate"],
        "o": t["object"]["value"],
        "w": t.get("base_weight", 1.0),
    }

triples = [parse_triple(t) for t in all_triples]

# Group triples by subject for easier subgraph extraction
from collections import defaultdict
by_subject = defaultdict(list)
by_object = defaultdict(list)
for t in triples:
    by_subject[t["s"]].append(t)
    by_object[t["o"]].append(t)

# Get all unique nodes
all_nodes = list(set([t["s"] for t in triples] + [t["o"] for t in triples]))

def get_neighborhood(seed, max_triples=5):
    """Get triples around a seed node."""
    result = []
    result.extend(by_subject.get(seed, []))
    result.extend(by_object.get(seed, []))
    random.shuffle(result)
    return result[:max_triples]

def get_subgraph(seeds, max_triples=15):
    """Get triples for multiple seed nodes."""
    result = []
    seen = set()
    for seed in seeds:
        for t in by_subject.get(seed, []) + by_object.get(seed, []):
            key = (t["s"], t["p"], t["o"])
            if key not in seen:
                seen.add(key)
                result.append(t)
    random.shuffle(result)
    return result[:max_triples]

def format_input(triples_list, metadata=""):
    """Format triples as COMPOSE input."""
    lines = []
    for t in triples_list:
        meta = f" [w={t['w']:.1f}]" if metadata else ""
        lines.append(f"[COMPOSE] ({t['s']}, {t['p']}, {t['o']}){meta}")
    return "\n".join(lines)

def source_nodes(triples_list):
    """Extract unique nodes from triples."""
    nodes = set()
    for t in triples_list:
        nodes.add(t["s"])
        nodes.add(t["o"])
    return sorted(nodes)

# Find rich nodes (many connections)
node_counts = defaultdict(int)
for t in triples:
    node_counts[t["s"]] += 1
    node_counts[t["o"]] += 1

rich_nodes = sorted(node_counts.keys(), key=lambda n: node_counts[n], reverse=True)

examples = []

# ============================================================
# FORMAT A: One-liners (~60 examples)
# 3-5 triples → single crisp sentence
# ============================================================

# Templates for one-liners
def gen_oneliner(ts):
    """Generate a one-liner from 3-5 triples."""
    s_nodes = set(t["s"] for t in ts)
    o_nodes = set(t["o"] for t in ts)
    preds = [t["p"] for t in ts]
    
    # Find the main subject (most common subject)
    from collections import Counter
    subj_counts = Counter(t["s"] for t in ts)
    main_subj = subj_counts.most_common(1)[0][0]
    
    # Build natural language
    facts = []
    for t in ts:
        if t["s"] == main_subj:
            if t["p"] == "is_a":
                facts.append(f"is {t['o']}")
            elif t["p"] == "authored":
                facts.append(f"developed {t['o']}")
            elif t["p"] == "related_to":
                facts.append(f"connects to {t['o']}")
            elif t["p"] == "part_of":
                facts.append(f"belongs to {t['o']}")
            elif t["p"] == "has_part":
                facts.append(f"includes {t['o']}")
            elif t["p"] == "enables":
                facts.append(f"enables {t['o']}")
            elif t["p"] == "uses":
                facts.append(f"employs {t['o']}")
            elif t["p"] == "supports":
                facts.append(f"supports {t['o']}")
            elif t["p"] == "preceded_by":
                facts.append(f"was preceded by {t['o']}")
            elif t["p"] == "followed_by":
                facts.append(f"was followed by {t['o']}")
            elif t["p"] == "contradicts":
                facts.append(f"stands in opposition to {t['o']}")
            elif t["p"] == "sourced_from":
                facts.append(f"originates from {t['o']}")
            elif t["p"] == "same_as":
                facts.append(f"is also known as {t['o']}")
            elif t["p"] == "examines":
                facts.append(f"examines {t['o']}")
            elif t["p"] == "caused_by":
                facts.append(f"is caused by {t['o']}")
            elif t["p"] == "encodes":
                facts.append(f"encodes {t['o']}")
            elif t["p"] == "studies":
                facts.append(f"studies {t['o']}")
            elif t["p"] == "governs":
                facts.append(f"governs {t['o']}")
            elif t["p"] == "specifies":
                facts.append(f"specifies {t['o']}")
            elif t["p"] == "questions":
                facts.append(f"questions {t['o']}")
            elif t["p"] == "investigates":
                facts.append(f"investigates {t['o']}")
            elif t["p"] == "operates_through":
                facts.append(f"operates through {t['o']}")
            elif t["p"] == "contrasts_with":
                facts.append(f"contrasts with {t['o']}")
            else:
                facts.append(f"{t['p']} {t['o']}")
        else:
            if t["p"] == "related_to" and t["o"] == main_subj:
                facts.append(f"is connected to {t['s']}")
            elif t["p"] == "authored" and t["o"] == main_subj:
                facts.append(f"was created by {t['s']}")
            elif t["p"] == "part_of" and t["o"] == main_subj:
                facts.append(f"contains {t['s']}")
    
    if not facts:
        return None
    
    if len(facts) == 1:
        output = f"{main_subj} {facts[0]}."
    elif len(facts) == 2:
        output = f"{main_subj} {facts[0]} and {facts[1]}."
    else:
        output = f"{main_subj} {', '.join(facts[:-1])}, and {facts[-1]}."
    
    return output

# Generate one-liners
used_seeds = set()
oneliner_count = 0
for node in rich_nodes:
    if oneliner_count >= 60:
        break
    if node in used_seeds:
        continue
    
    ts = get_neighborhood(node, max_triples=random.randint(3, 5))
    if len(ts) < 3:
        continue
    
    output = gen_oneliner(ts)
    if output and len(output) > 30:
        used_seeds.add(node)
        examples.append({
            "input": format_input(ts),
            "output": output,
            "scale": "oneliner",
            "source_nodes": source_nodes(ts)
        })
        oneliner_count += 1

# ============================================================
# FORMAT B: Bullet points (~40 examples)
# 10-15 triples → structured bullet list
# ============================================================

def gen_bullets(ts, topic):
    """Generate bullet-point summary from 10-15 triples."""
    lines = [f"**{topic}** — Key Facts:\n"]
    
    for t in ts:
        if t["p"] == "is_a":
            lines.append(f"- {t['s']} is classified as {t['o']}")
        elif t["p"] == "authored":
            lines.append(f"- {t['s']} created/authored {t['o']}")
        elif t["p"] == "related_to":
            lines.append(f"- {t['s']} relates to {t['o']}")
        elif t["p"] == "part_of":
            lines.append(f"- {t['s']} is part of {t['o']}")
        elif t["p"] == "has_part":
            lines.append(f"- {t['s']} includes {t['o']}")
        elif t["p"] == "enables":
            lines.append(f"- {t['s']} enables {t['o']}")
        elif t["p"] == "uses":
            lines.append(f"- {t['s']} uses {t['o']}")
        elif t["p"] == "supports":
            lines.append(f"- {t['s']} supports {t['o']}")
        elif t["p"] == "preceded_by":
            lines.append(f"- {t['s']} was preceded by {t['o']}")
        elif t["p"] == "followed_by":
            lines.append(f"- {t['s']} followed {t['o']}")
        elif t["p"] == "contradicts":
            lines.append(f"- {t['s']} contradicts {t['o']}")
        elif t["p"] == "sourced_from":
            lines.append(f"- {t['s']} comes from {t['o']}")
        elif t["p"] == "same_as":
            lines.append(f"- {t['s']} = {t['o']}")
        elif t["p"] == "caused_by":
            lines.append(f"- {t['s']} is caused by {t['o']}")
        elif t["p"] == "examines":
            lines.append(f"- {t['s']} examines {t['o']}")
        elif t["p"] == "studies":
            lines.append(f"- {t['s']} studies {t['o']}")
        elif t["p"] == "investigates":
            lines.append(f"- {t['s']} investigates {t['o']}")
        elif t["p"] == "encodes":
            lines.append(f"- {t['s']} encodes {t['o']}")
        elif t["p"] == "governs":
            lines.append(f"- {t['s']} governs {t['o']}")
        elif t["p"] == "questions":
            lines.append(f"- {t['s']} questions {t['o']}")
        elif t["p"] == "operates_through":
            lines.append(f"- {t['s']} operates through {t['o']}")
        elif t["p"] == "contrasts_with":
            lines.append(f"- {t['s']} contrasts with {t['o']}")
        elif t["p"] == "specifies":
            lines.append(f"- {t['s']} specifies {t['o']}")
        else:
            lines.append(f"- {t['s']} {t['p']} {t['o']}")
    
    return "\n".join(lines)

bullet_count = 0
for node in rich_nodes:
    if bullet_count >= 40:
        break
    if node in used_seeds:
        continue
    
    ts = get_subgraph([node], max_triples=random.randint(10, 15))
    if len(ts) < 8:
        # Try expanding with neighbors
        neighbors = [t["o"] for t in by_subject.get(node, [])] + [t["s"] for t in by_object.get(node, [])]
        ts = get_subgraph([node] + neighbors[:3], max_triples=random.randint(10, 15))
    
    if len(ts) < 8:
        continue
    
    used_seeds.add(node)
    output = gen_bullets(ts, node)
    examples.append({
        "input": format_input(ts),
        "output": output,
        "scale": "bullets",
        "source_nodes": source_nodes(ts)
    })
    bullet_count += 1

# ============================================================
# FORMAT C: Q&A style (~40 examples)
# ============================================================

qa_templates = [
    ("What is {topic}?", "Based on the knowledge graph, {topic} {facts}."),
    ("How does {topic} work?", "According to the graph, {topic} {facts}."),
    ("What are the key aspects of {topic}?", "The knowledge graph indicates that {topic} {facts}."),
    ("Tell me about {topic}.", "From the available triples, {topic} {facts}."),
    ("What is the significance of {topic}?", "The graph reveals that {topic} {facts}."),
    ("How is {topic} classified?", "In the knowledge graph, {topic} {facts}."),
    ("What connects to {topic}?", "The graph shows that {topic} {facts}."),
]

def gen_qa(ts, topic):
    """Generate Q&A from triples."""
    q_template, a_template = random.choice(qa_templates)
    
    facts = []
    for t in ts:
        if t["s"] == topic:
            if t["p"] == "is_a":
                facts.append(f"is a type of {t['o']}")
            elif t["p"] == "related_to":
                facts.append(f"is connected to {t['o']}")
            elif t["p"] == "authored":
                facts.append(f"created {t['o']}")
            elif t["p"] == "enables":
                facts.append(f"makes possible {t['o']}")
            elif t["p"] == "has_part":
                facts.append(f"contains {t['o']}")
            elif t["p"] == "part_of":
                facts.append(f"belongs to {t['o']}")
            elif t["p"] == "uses":
                facts.append(f"utilizes {t['o']}")
            elif t["p"] == "supports":
                facts.append(f"provides support for {t['o']}")
            elif t["p"] == "examines":
                facts.append(f"examines {t['o']}")
            elif t["p"] == "studies":
                facts.append(f"studies {t['o']}")
            elif t["p"] == "same_as":
                facts.append(f"is equivalent to {t['o']}")
            elif t["p"] == "contradicts":
                facts.append(f"stands in tension with {t['o']}")
            elif t["p"] == "sourced_from":
                facts.append(f"derives from {t['o']}")
            elif t["p"] == "preceded_by":
                facts.append(f"was preceded by {t['o']}")
            elif t["p"] == "followed_by":
                facts.append(f"followed {t['o']}")
            elif t["p"] == "caused_by":
                facts.append(f"results from {t['o']}")
            else:
                facts.append(f"{t['p']} {t['o']}")
        elif t["o"] == topic:
            if t["p"] == "is_a":
                facts.append(f"has {t['s']} as an instance")
            elif t["p"] == "authored":
                facts.append(f"was developed by {t['s']}")
            elif t["p"] == "related_to":
                facts.append(f"is connected to {t['s']}")
            elif t["p"] == "part_of":
                facts.append(f"encompasses {t['s']}")
            elif t["p"] == "uses":
                facts.append(f"is used by {t['s']}")
            elif t["p"] == "supports":
                facts.append(f"is supported by {t['s']}")
            elif t["p"] == "enables":
                facts.append(f"is enabled by {t['s']}")
            elif t["p"] == "sourced_from":
                facts.append(f"is the source of {t['s']}")
    
    if not facts:
        return None
    
    if len(facts) == 1:
        fact_str = facts[0]
    elif len(facts) == 2:
        fact_str = f"{facts[0]} and {facts[1]}"
    else:
        fact_str = f"{', '.join(facts[:-1])}, and {facts[-1]}"
    
    q = q_template.format(topic=topic)
    a = a_template.format(topic=topic, facts=fact_str)
    return f"Q: {q}\nA: {a}"

qa_count = 0
for node in rich_nodes:
    if qa_count >= 40:
        break
    if node in used_seeds:
        continue
    
    ts = get_neighborhood(node, max_triples=random.randint(4, 8))
    if len(ts) < 3:
        continue
    
    output = gen_qa(ts, node)
    if output:
        used_seeds.add(node)
        examples.append({
            "input": format_input(ts),
            "output": output,
            "scale": "qa",
            "source_nodes": source_nodes(ts)
        })
        qa_count += 1

# ============================================================
# FORMAT D: Structured with headers (~30 examples)
# 20-40 triples → markdown with ## headers
# ============================================================

def gen_structured(ts, topic):
    """Generate markdown-structured summary."""
    sections = defaultdict(list)
    
    for t in ts:
        if t["p"] in ("is_a", "same_as"):
            sections["Classification"].append(t)
        elif t["p"] in ("authored", "sourced_from"):
            sections["Origins & Authors"].append(t)
        elif t["p"] in ("has_part", "part_of"):
            sections["Structure & Components"].append(t)
        elif t["p"] in ("enables", "supports", "uses"):
            sections["Relationships & Applications"].append(t)
        elif t["p"] in ("related_to",):
            sections["Connections"].append(t)
        elif t["p"] in ("contradicts", "contrasts_with"):
            sections["Tensions & Oppositions"].append(t)
        elif t["p"] in ("preceded_by", "followed_by"):
            sections["Historical Context"].append(t)
        elif t["p"] in ("examines", "studies", "investigates", "questions"):
            sections["Scope & Focus"].append(t)
        else:
            sections["Other Relations"].append(t)
    
    lines = [f"# {topic}\n"]
    
    for section_name, section_triples in sections.items():
        if not section_triples:
            continue
        lines.append(f"\n## {section_name}\n")
        for t in section_triples:
            if t["p"] == "is_a":
                lines.append(f"- {t['s']} is classified as **{t['o']}**")
            elif t["p"] == "same_as":
                lines.append(f"- {t['s']} is equivalent to **{t['o']}**")
            elif t["p"] == "authored":
                lines.append(f"- **{t['s']}** authored/created {t['o']}")
            elif t["p"] == "sourced_from":
                lines.append(f"- {t['s']} originates from **{t['o']}**")
            elif t["p"] == "has_part":
                lines.append(f"- {t['s']} includes {t['o']}")
            elif t["p"] == "part_of":
                lines.append(f"- {t['s']} is part of {t['o']}")
            elif t["p"] == "enables":
                lines.append(f"- {t['s']} enables {t['o']}")
            elif t["p"] == "supports":
                lines.append(f"- {t['s']} supports {t['o']}")
            elif t["p"] == "uses":
                lines.append(f"- {t['s']} uses {t['o']}")
            elif t["p"] == "related_to":
                lines.append(f"- {t['s']} ↔ {t['o']}")
            elif t["p"] == "contradicts":
                lines.append(f"- {t['s']} ⚡ contradicts {t['o']}")
            elif t["p"] == "preceded_by":
                lines.append(f"- {t['s']} was preceded by {t['o']}")
            elif t["p"] == "followed_by":
                lines.append(f"- {t['s']} was followed by {t['o']}")
            elif t["p"] == "examines":
                lines.append(f"- {t['s']} examines {t['o']}")
            elif t["p"] == "studies":
                lines.append(f"- {t['s']} studies {t['o']}")
            elif t["p"] == "investigates":
                lines.append(f"- {t['s']} investigates {t['o']}")
            elif t["p"] == "questions":
                lines.append(f"- {t['s']} questions {t['o']}")
            else:
                lines.append(f"- {t['s']} {t['p']} {t['o']}")
    
    return "\n".join(lines)

struct_count = 0
for node in rich_nodes:
    if struct_count >= 30:
        break
    if node in used_seeds:
        continue
    
    neighbors = [t["o"] for t in by_subject.get(node, [])] + [t["s"] for t in by_object.get(node, [])]
    ts = get_subgraph([node] + neighbors[:8], max_triples=random.randint(20, 35))
    
    if len(ts) < 15:
        continue
    
    used_seeds.add(node)
    output = gen_structured(ts, node)
    examples.append({
        "input": format_input(ts),
        "output": output,
        "scale": "structured",
        "source_nodes": source_nodes(ts)
    })
    struct_count += 1

# ============================================================
# FORMAT E: Hedged / uncertain (~30 examples)
# Mixed confidence triples → hedged NL
# ============================================================

def gen_hedged(ts):
    """Generate hedged output with varying confidence language."""
    # Assign fake confidence levels for training
    for t in ts:
        t["confidence"] = random.choice([0.3, 0.5, 0.7, 0.85, 0.95])
    
    high_conf = [t for t in ts if t["confidence"] >= 0.85]
    med_conf = [t for t in ts if 0.5 <= t["confidence"] < 0.85]
    low_conf = [t for t in ts if t["confidence"] < 0.5]
    
    parts = []
    
    if high_conf:
        facts = []
        for t in high_conf:
            facts.append(f"{t['s']} {t['p']} {t['o']}")
        parts.append(f"It is well-established that {'; '.join(facts)}.")
    
    if med_conf:
        facts = []
        for t in med_conf:
            facts.append(f"{t['s']} {t['p']} {t['o']}")
        parts.append(f"The evidence suggests that {'; '.join(facts)}, though this warrants further investigation.")
    
    if low_conf:
        facts = []
        for t in low_conf:
            facts.append(f"{t['s']} {t['p']} {t['o']}")
        parts.append(f"There is tentative evidence that {'; '.join(facts)}, but these connections are uncertain and may not hold under scrutiny.")
    
    return " ".join(parts)

def format_input_with_confidence(ts):
    """Format with confidence metadata."""
    lines = []
    for t in ts:
        lines.append(f"[COMPOSE] ({t['s']}, {t['p']}, {t['o']}) [confidence={t.get('confidence', t['w']):.2f}]")
    return "\n".join(lines)

hedged_count = 0
hedged_used = set()
for node in all_nodes:
    if hedged_count >= 30:
        break
    if node in hedged_used:
        continue
    
    ts = get_neighborhood(node, max_triples=random.randint(5, 10))
    if len(ts) < 4:
        continue
    
    # Assign confidence
    for t in ts:
        t["confidence"] = random.choice([0.3, 0.5, 0.7, 0.85, 0.95])
    
    output = gen_hedged(ts)
    if output and len(output) > 50:
        hedged_used.add(node)
        examples.append({
            "input": format_input_with_confidence(ts),
            "output": output,
            "scale": "hedged",
            "source_nodes": source_nodes(ts)
        })
        hedged_count += 1

# Shuffle and write
random.shuffle(examples)

outpath = "/Users/zonk1024/projects/valence-plasmon/data/compose/batch3-formats.jsonl"
with open(outpath, "w") as f:
    for ex in examples:
        f.write(json.dumps(ex) + "\n")

print(f"Generated {len(examples)} examples:")
from collections import Counter
counts = Counter(ex["scale"] for ex in examples)
for scale, count in sorted(counts.items()):
    print(f"  {scale}: {count}")
print(f"Written to {outpath}")

# Capstone: End-to-End AIOps Platform — Lab Guide

## Build SmartDine's Crisis Response System
## The Scenario

It's Friday 7:15 PM. SmartDine operates 200+ restaurants across 5 cities. A routine payment-service deployment (`change_id=D-4721`, version `v2.8.1`) introduced a database connection pool misconfiguration during peak dinner rush.

Within 8 minutes:
- **Order processing** slowed 4x
- **Kitchen display systems** lagged by 45 seconds
- **Payment services** failed intermittently (34% error rate)
- **Delivery coordination** broke — drivers got stale routing
- **300+ alerts** fired across 3 monitoring tools
- Three separate teams started investigating independently

**Revenue is bleeding at $12,000/minute.** The CTO needs this resolved NOW.

**Your mission:** Build the AIOps crisis response system, function by function, using what you learned in every module. You'll implement 7 core functions and make 2 configuration changes — each one representing a key AIOps concept from the course.

## What You'll Build

| Edit | Module | What You Implement | Concept |
|------|--------|-------------------|---------|
| 1 | M2 (Data Eng) | `correlate_alerts()` | Noise collapse: 312 alerts → 3 incidents |
| 2 | M3 (AI/ML) | `calculate_ensemble_score()` | Multi-model fusion for anomaly detection |
| 3 | M3 (AI/ML) | Config: anomaly_sensitivity 0.7→0.9 | Tuning detection sensitivity |
| 4 | M4 (LLMOps) | `build_incident_prompt()` | Chain-of-thought prompt engineering |
| 5 | M5 (Platform) | `evaluate_policies()` | Policy-as-code governance |
| 6 | M6 (Advanced) | `should_auto_heal()` | Confidence-based self-healing |
| 7 | M6 (Advanced) | Config: healing_threshold 0.90→0.80 | Tuning auto-resolution aggressiveness |
| 8 | M7 (Security) | `build_audit_entry()` | Hash-chained tamper-proof logging |
| 9 | M8 (ROI) | `calculate_roi()` | Business value calculation |

---

## Setup (5 minutes)

### Step 1 — Start the Lab

```bash
cd capstone-aiops
docker compose up -d --build
```

Wait 30 seconds for all services to start.

### Step 2 — Verify Health

```bash
curl -s http://localhost:7000/health | python3 -m json.tool
```

**Expected output:**
```json
{
    "status": "healthy",
    "service": "SmartDine Capstone AIOps Gateway",
    "module": "capstone",
    "lesson": 42,
    "mode": "mock",
    "todo_functions_remaining": 7
}
```

You have 7 functions to implement. The number goes down as you build each one.

### Step 3 — See the Big Picture

```bash
curl -s http://localhost:7000/overview | python3 -m json.tool
```

Check the `build_progress` section — everything shows "TODO" right now. By the end of this lab, every item will show "DONE".

### Step 4 — Open Grafana

Open http://localhost:3000 (login: admin/admin, skip password change).

The **Capstone: SmartDine Peak-Hour Crisis** dashboard shows 20 panels across 5 rows. Most panels will be empty until you start building and testing your functions.

### Troubleshooting — Setup

| Problem | Cause | Fix |
|---------|-------|-----|
| `docker compose up` fails | Docker not running | Start Docker: `sudo systemctl start docker` |
| Port 7000 already in use | Another lab running | Stop it: `docker compose -f ../module-X/docker-compose.yml down` |
| Health check returns error | Service still starting | Wait 30 seconds and retry |
| Grafana won't load | Port 3000 conflict | Check: `lsof -i :3000` and kill the process |

---

## Phase 1 — Observe the Crisis (5 minutes)

**Modules:** 0-1 (Foundations) — this phase is pre-built so you can see what you're working with

### 1.1 — View the Crisis

```bash
curl -s http://localhost:7000/crisis/status | python3 -m json.tool
```

**What to observe:**
- **Timeline** — The cascade from 19:15 (deployment) to 19:28 (customer complaints)
- **Telemetry contract** — The 5 identity fields (service, env, version, change_id, owner) that make correlation possible
- **SLO status** — Payment service SLO breached at 96.2% (target 99.9%)
- **Traditional vs AIOps** — 60+ minutes manual vs 8-12 minutes with AIOps

This is the raw crisis. Now you need to build the system that resolves it.

---

## Linux File Editing Quick Reference

Since this lab runs in a VM, you'll use terminal-based editors to modify code files. Here are your two options:

**nano** (beginner-friendly):
```bash
nano filename.py          # Open file
Ctrl+O, Enter            # Save
Ctrl+X                   # Exit
```

**vi/vim** (advanced):
```bash
vi filename.py            # Open file
i                         # Enter insert mode
Esc                       # Exit insert mode
:wq                       # Save and quit
:q!                       # Quit without saving
```

**Helpful commands:**
```bash
grep -n "search_text" filename.py     # Find line number
nano +LINE_NUMBER filename.py         # Open at specific line
vi +LINE_NUMBER filename.py           # Open at specific line
```

All edits in this lab are in **one file**: `services/capstone-gateway/src/main.py`

---

## Phase 2 — Build the Data Pipeline (8 minutes)

**Module 2 — Data Engineering: Alert Correlation**

Without this function, 312 raw alerts are just noise. Your job is to collapse them into actionable incidents.

### 2.1 — See the TODO

First, try the endpoint without implementing the function:

```bash
curl -s -X POST http://localhost:7000/telemetry/ingest \
  -H "Content-Type: application/json" \
  -d '{}' | python3 -m json.tool
```

You'll see a TODO message telling you to implement `correlate_alerts()`.

### Edit 1 — Implement `correlate_alerts()`

**Editing tip:** Use `grep -n "TODO 1" services/capstone-gateway/src/main.py` to find the function, then `nano +LINE_NUMBER services/capstone-gateway/src/main.py` to jump there.

**Find the stub function (search for `# === TODO 1`):**
```python
def correlate_alerts(raw_alerts, services):
    return None
```

**Replace with:**
```python
def correlate_alerts(raw_alerts, services):
    correlated_incidents = 3

    noise_ratio = f"{raw_alerts // correlated_incidents}:1"

    primary_incident = {
        "id": "INC-2024-4721",
        "root_service": "payment-service",
        "change_id": "D-4721",
        "impact_chain": "payment-service → order-service → kitchen-display → delivery-coordinator",
        "correlation_confidence": 0.92,
    }

    secondary_incidents = [
        {"id": "INC-2024-4722", "description": "Invoice generation delays (downstream of payment)", "severity": "medium"},
        {"id": "INC-2024-4723", "description": "Analytics data gap (missing payment events)", "severity": "low"},
    ]

    return {
        "correlated_incidents": correlated_incidents,
        "noise_ratio": noise_ratio,
        "primary_incident": primary_incident,
        "secondary_incidents": secondary_incidents,
    }
```

### 2.2 — Rebuild and Test

```bash
docker compose up -d --build
sleep 10
curl -s -X POST http://localhost:7000/telemetry/ingest \
  -H "Content-Type: application/json" \
  -d '{}' | python3 -m json.tool
```

**What to verify:**
- `correlation_result` shows your data — 312 alerts collapsed into 3 incidents (104:1 ratio!)
- `primary_incident` correctly identifies payment-service and change D-4721
- The "without_pipeline" vs "with_pipeline" comparison shows the value of what you just built

### Troubleshooting — Phase 2

| Problem | Cause | Fix |
|---------|-------|-----|
| Still seeing TODO message | Forgot to rebuild | Run `docker compose up -d --build` after editing |
| Python syntax error in logs | Indentation or quote issue | Check `docker compose logs capstone-gateway` for the error |
| `grep` can't find TODO 1 | Wrong directory | Make sure you're in `capstone-aiops/` directory |
| `nano` not found | Editor not installed | Use `vi` instead, or install: `apt-get install nano` |

---

## Phase 3 — Build ML Detection (8 minutes)

**Module 3 — AI/ML: Ensemble Anomaly Scoring**

Individual ML models disagree. Your ensemble function combines them into one reliable signal.

### 3.1 — See the TODO

```bash
curl -s -X POST http://localhost:7000/anomaly/detect \
  -H "Content-Type: application/json" \
  -d '{}' | python3 -m json.tool
```

### Edit 2 — Implement `calculate_ensemble_score()`

**Editing tip:** Use `grep -n "TODO 2" services/capstone-gateway/src/main.py` to find the function.

**Find the stub (search for `# === TODO 2`):**
```python
def calculate_ensemble_score(model_scores, sensitivity):
    return None
```

**Replace with:**
```python
def calculate_ensemble_score(model_scores, sensitivity):
    ensemble_score = round(sum(model_scores) / len(model_scores), 4)

    is_anomaly = ensemble_score > 0.6

    if ensemble_score > 0.85:
        severity = "critical"
    elif ensemble_score > 0.7:
        severity = "high"
    else:
        severity = "medium"

    adjusted_lead_time = round(12 + (sensitivity - 0.7) * 30, 1)

    return {
        "ensemble_score": ensemble_score,
        "is_anomaly": is_anomaly,
        "severity": severity,
        "adjusted_lead_time": adjusted_lead_time,
    }
```

### Edit 3 — Increase Anomaly Sensitivity

The default sensitivity of 0.7 misses early warning signals. At 0.9, the system detects the crisis 3 minutes faster.

**Editing tip:** Use `grep -n "anomaly_sensitivity" services/capstone-gateway/src/main.py` to find the config.

**Find:**
```python
    "anomaly_sensitivity": 0.7,
```

**Change to:**
```python
    "anomaly_sensitivity": 0.9,
```

### 3.2 — Rebuild and Test

```bash
docker compose up -d --build
sleep 10
curl -s -X POST http://localhost:7000/anomaly/detect \
  -H "Content-Type: application/json" \
  -d '{}' | python3 -m json.tool
```

**What to verify:**
- `ensemble_result.combined_score` shows a real number (your function calculated it!)
- `ensemble_result.is_anomaly` is `true`
- `sensitivity` shows 0.9 (your config change)
- `prediction.lead_time_minutes` is higher than 12 (sensitivity boost)

### Troubleshooting — Phase 3

| Problem | Cause | Fix |
|---------|-------|-----|
| Still seeing TODO message | Forgot to rebuild | Run `docker compose up -d --build` |
| Ensemble score looks wrong | Check your math | Should be average of model_scores list |
| Sensitivity still 0.7 | Edited wrong line | Look for `ANOMALY_CONFIG` dict, not the comment |
| Division by zero error | Empty model_scores list | This shouldn't happen in normal use — check your function |

---

## Phase 4 — Build AI Explanation (8 minutes)

**Module 4 — LLMOps: Prompt Engineering**

The LLM is only as good as the prompt you give it. Your function crafts the chain-of-thought prompt that turns raw data into a useful explanation.

### 4.1 — See the TODO

```bash
curl -s -X POST http://localhost:7000/incident/explain \
  -H "Content-Type: application/json" \
  -d '{}' | python3 -m json.tool
```

### Edit 4 — Implement `build_incident_prompt()`

**Editing tip:** Use `grep -n "TODO 3" services/capstone-gateway/src/main.py` to find the function.

**Find the stub (search for `# === TODO 3`):**
```python
def build_incident_prompt(service, change_id, metrics_summary):
    return None
```

**Replace with:**
```python
def build_incident_prompt(service, change_id, metrics_summary):
    prompt = (
        f"You are an AIOps incident analyst. Analyze step-by-step.\n\n"
        f"Incident context:\n"
        f"- Service: {service}\n"
        f"- Change ID: {change_id}\n"
        f"- Metrics: {metrics_summary}\n\n"
        f"Instructions:\n"
        f"1. Identify the root cause from the metrics\n"
        f"2. Trace the impact chain to downstream services\n"
        f"3. Recommend a fix with estimated recovery time\n"
        f"4. Suggest a prevention policy for future deployments\n\n"
        f"Respond with: summary, root_cause, impact_chain, recommended_fix, prevention."
    )

    return {
        "prompt": prompt,
        "technique": "chain-of-thought",
        "guardrails": [
            "Validate referenced services exist in topology",
            "Check confidence > 0.85 before auto-action",
            "Flag if root cause references unknown change_id",
        ],
    }
```

### 4.2 — Rebuild and Test

```bash
docker compose up -d --build
sleep 10
curl -s -X POST http://localhost:7000/incident/explain \
  -H "Content-Type: application/json" \
  -d '{}' | python3 -m json.tool
```

**What to verify:**
- `prompt_engineering.your_prompt` shows the prompt YOU wrote
- It contains "payment-service", "D-4721", and "Analyze step-by-step"
- `prompt_engineering.technique` shows "chain-of-thought"
- `prompt_engineering.guardrails` shows your safety checks

### 4.3 — Explore RAG and Classification (pre-built)

These endpoints show how your prompt connects to the broader LLM pipeline:

```bash
curl -s -X POST http://localhost:7000/incident/rag-query \
  -H "Content-Type: application/json" \
  -d '{"query": "connection pool exhaustion during peak traffic"}' \
  | python3 -m json.tool
```

```bash
curl -s -X POST http://localhost:7000/incident/classify \
  -H "Content-Type: application/json" \
  -d '{}' | python3 -m json.tool
```

### Troubleshooting — Phase 4

| Problem | Cause | Fix |
|---------|-------|-----|
| Still seeing TODO message | Forgot to rebuild | Run `docker compose up -d --build` |
| Prompt missing service name | Check f-string formatting | Make sure `{service}` is in the prompt string |
| Guardrails empty list | Need at least 2 items | Add string items to the guardrails list |
| Python syntax error | Mismatched quotes in f-string | Use consistent quote style (don't mix `"` and `'` inside f-strings) |

---

## Phase 5 — Build Policy Engine (8 minutes)

**Module 5 — Platform Engineering: Policy-as-Code**

The rollback is already done (pre-built). But YOUR policy engine validates whether it passed governance checks.

### 5.1 — Run the Rollback First

```bash
curl -s -X POST http://localhost:7000/platform/rollback \
  -H "Content-Type: application/json" \
  -d '{}' | python3 -m json.tool
```

### 5.2 — See the TODO

```bash
curl -s -X POST http://localhost:7000/platform/policy-check \
  -H "Content-Type: application/json" \
  -d '{"action": "rollback"}' | python3 -m json.tool
```

### Edit 5 — Implement `evaluate_policies()`

**Editing tip:** Use `grep -n "TODO 4" services/capstone-gateway/src/main.py` to find the function.

**Find the stub (search for `# === TODO 4`):**
```python
def evaluate_policies(action, service_version, pool_size):
    return None
```

**Replace with:**
```python
def evaluate_policies(action, service_version, pool_size):
    results = [
        {
            "policy": "deployment_has_owner",
            "result": "PASS",
            "detail": "owner=payments-squad",
        },
        {
            "policy": "image_signed",
            "result": "PASS",
            "detail": "Cosign signature verified",
        },
        {
            "policy": "connection_pool_min_50",
            "result": "PASS" if pool_size >= 50 else "FAIL",
            "detail": f"pool_size={pool_size} {'meets' if pool_size >= 50 else 'below'} minimum of 50",
        },
        {
            "policy": "resource_limits_set",
            "result": "PASS",
            "detail": "CPU/memory limits defined",
        },
    ]

    return results
```

### 5.3 — Rebuild and Test

```bash
docker compose up -d --build
sleep 10
curl -s -X POST http://localhost:7000/platform/policy-check \
  -H "Content-Type: application/json" \
  -d '{"action": "rollback"}' | python3 -m json.tool
```

**What to verify:**
- All 4 policies show "PASS" (the rollback target v2.7.3 has pool_size=100)
- `connection_pool_min_50` passes because 100 >= 50
- `overall` shows "ALL_POLICIES_PASSED"
- `new_policy_recommendation` suggests the policy that would have prevented this incident

### Troubleshooting — Phase 5

| Problem | Cause | Fix |
|---------|-------|-----|
| Still seeing TODO message | Forgot to rebuild | Run `docker compose up -d --build` |
| Policy shows FAIL unexpectedly | Check pool_size logic | The condition is `pool_size >= 50` |
| Missing policy in results | List too short | Make sure you have at least 4 policy dicts |
| Python error about f-string | Quote mismatch | Check f-string has matching quotes |

---

## Phase 6 — Build Self-Healing (8 minutes)

**Module 6 — Advanced AIOps: Autonomous Healing**

This is the function that decides whether to fix the crisis automatically or wake up a human at 7 PM on a Friday.

### 6.1 — See the TODO

```bash
curl -s -X POST http://localhost:7000/healing/auto-resolve \
  -H "Content-Type: application/json" \
  -d '{}' | python3 -m json.tool
```

### Edit 6 — Implement `should_auto_heal()`

**Editing tip:** Use `grep -n "TODO 5" services/capstone-gateway/src/main.py` to find the function.

**Find the stub (search for `# === TODO 5`):**
```python
def should_auto_heal(confidence, threshold):
    return None
```

**Replace with:**
```python
def should_auto_heal(confidence, threshold):
    auto_resolved = confidence >= threshold

    if auto_resolved:
        decision = "AUTO_EXECUTE"
        mttr_seconds = 127
        explanation = f"Confidence {confidence} meets threshold {threshold} — auto-executing remediation"
    else:
        decision = "ESCALATE_TO_HUMAN"
        mttr_seconds = 3600
        explanation = f"Confidence {confidence} below threshold {threshold} — escalating to on-call engineer"

    return {
        "decision": decision,
        "auto_resolved": auto_resolved,
        "mttr_seconds": mttr_seconds,
        "explanation": explanation,
    }
```

### Edit 7 — Lower Healing Threshold

The default threshold of 0.90 is conservative. During peak hours, SmartDine wants faster auto-resolution.

**Editing tip:** Use `grep -n "healing_confidence_threshold" services/capstone-gateway/src/main.py` to find the config.

**Find:**
```python
    "healing_confidence_threshold": 0.90,
```

**Change to:**
```python
    "healing_confidence_threshold": 0.80,
```

### 6.2 — Rebuild and Test

```bash
docker compose up -d --build
sleep 10
curl -s -X POST http://localhost:7000/healing/auto-resolve \
  -H "Content-Type: application/json" \
  -d '{}' | python3 -m json.tool
```

**What to verify:**
- `diagnosis.decision` shows "AUTO_EXECUTE" (confidence 0.92 >= threshold 0.80)
- `healing_action.auto_resolved` is `true`
- `healing_action.total_mttr_seconds` is 127 (just over 2 minutes!)
- Compare: without your function, this would have taken 3600 seconds (1 hour)

### 6.3 — Validate with Chaos Testing (pre-built)

```bash
curl -s -X POST http://localhost:7000/chaos/test \
  -H "Content-Type: application/json" \
  -d '{"type": "connection_pool_exhaustion"}' \
  | python3 -m json.tool
```

### Troubleshooting — Phase 6

| Problem | Cause | Fix |
|---------|-------|-----|
| Decision shows "ESCALATE_TO_HUMAN" | Threshold still 0.90 (close to confidence 0.92) | Lower threshold to 0.80 in Edit 7 |
| Still seeing TODO message | Forgot to rebuild | Run `docker compose up -d --build` |
| MTTR shows 3600 | auto_resolved is False | Check your `confidence >= threshold` logic |
| Threshold still 0.90 | Edited wrong line or forgot rebuild | Look for `HEALING_CONFIG` dict |

---

## Phase 7 — Build Audit Trail (8 minutes)

**Module 7 — Security & Governance: Hash-Chained Logging**

Every action in this lab should be tamper-proof. Your function creates audit entries where each one is cryptographically linked to the previous — like a mini blockchain.

### 7.1 — Check Current Audit Trail

```bash
curl -s http://localhost:7000/audit/trail | python3 -m json.tool
```

Notice `chain_integrity` shows "INCOMPLETE" and hashes show "TODO_NOT_IMPLEMENTED".

### Edit 8 — Implement `build_audit_entry()`

**Editing tip:** Use `grep -n "TODO 6" services/capstone-gateway/src/main.py` to find the function.

**Find the stub (search for `# === TODO 6`):**
```python
def build_audit_entry(action, module, details, previous_hash):
    return None
```

**Replace with:**
```python
def build_audit_entry(action, module, details, previous_hash):
    entry = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "action": action,
        "module": module,
        "details": details,
        "hash": hashlib.sha256(f"{action}{module}{details}".encode()).hexdigest()[:16],
        "previous_hash": previous_hash,
    }

    return entry
```

### 7.2 — Rebuild and Test

```bash
docker compose up -d --build
sleep 10
```

Run a few commands to generate audit entries with real hashes:

```bash
curl -s http://localhost:7000/crisis/status > /dev/null
curl -s -X POST http://localhost:7000/security/scan \
  -H "Content-Type: application/json" \
  -d '{"type": "post_incident"}' > /dev/null
curl -s -X POST http://localhost:7000/compliance/check \
  -H "Content-Type: application/json" \
  -d '{}' > /dev/null
```

Now check the audit trail:

```bash
curl -s http://localhost:7000/audit/trail | python3 -m json.tool
```

**What to verify:**
- `chain_integrity` now shows "VALID"
- Each entry has a real 16-character `hash` (not "TODO_NOT_IMPLEMENTED")
- Each entry's `previous_hash` points to the hash of the entry before it — this is the chain
- If anyone tampered with an entry, the hashes wouldn't match

### Troubleshooting — Phase 7

| Problem | Cause | Fix |
|---------|-------|-----|
| Hashes still show "TODO_NOT_IMPLEMENTED" | Forgot to rebuild | Run `docker compose up -d --build` |
| Chain integrity still "INCOMPLETE" | No commands run after rebuild | Run crisis/status and security/scan to generate new entries |
| Hash is None or empty | Check hashlib import | `hashlib` is already imported at the top of main.py |
| Python error about datetime | Check datetime import | `datetime` is already imported at the top of main.py |

---

## Phase 8 — Build ROI Calculator (5 minutes)

**Module 8 — Industry & ROI: Business Value**

This is how you convince the board that AIOps is worth the investment. Your function does the math.

### 8.1 — See the TODO

```bash
curl -s -X POST http://localhost:7000/roi/calculate \
  -H "Content-Type: application/json" \
  -d '{}' | python3 -m json.tool
```

### Edit 9 — Implement `calculate_roi()`

**Editing tip:** Use `grep -n "TODO 7" services/capstone-gateway/src/main.py` to find the function.

**Find the stub (search for `# === TODO 7`):**
```python
def calculate_roi(revenue_per_min, aiops_minutes, manual_minutes, annual_incidents, annual_cost):
    return None
```

**Replace with:**
```python
def calculate_roi(revenue_per_min, aiops_minutes, manual_minutes, annual_incidents, annual_cost):
    savings_this_incident = revenue_per_min * (manual_minutes - aiops_minutes)

    annual_savings = savings_this_incident * annual_incidents

    roi_pct = round(((annual_savings - annual_cost) / annual_cost) * 100, 1)

    payback_days = round(365 * annual_cost / annual_savings)

    return {
        "savings_this_incident": savings_this_incident,
        "annual_savings": annual_savings,
        "roi_percentage": roi_pct,
        "payback_days": payback_days,
    }
```

### 8.2 — Rebuild and Test

```bash
docker compose up -d --build
sleep 10
curl -s -X POST http://localhost:7000/roi/calculate \
  -H "Content-Type: application/json" \
  -d '{}' | python3 -m json.tool
```

**What to verify:**
- `your_calculation.savings_this_incident` = $624,000 (12000 × 52 minutes saved)
- `your_calculation.annual_savings` = $29,328,000 (47 incidents × $624K each)
- `your_calculation.roi_percentage` > 3000% (massive ROI)
- `your_calculation.payback_days` = about 11 days

### Troubleshooting — Phase 8

| Problem | Cause | Fix |
|---------|-------|-----|
| Still seeing TODO message | Forgot to rebuild | Run `docker compose up -d --build` |
| ROI is negative | Check your formula | `((annual_savings - annual_cost) / annual_cost) * 100` |
| Division by zero | annual_cost is 0 | This shouldn't happen — the endpoint passes 850000.0 |
| Numbers look wrong | Check parameter order | `revenue_per_min, aiops_minutes, manual_minutes, annual_incidents, annual_cost` |

---

## Phase 9 — Resolution (5 minutes)

### 9.1 — Resolve the Crisis

```bash
curl -s -X POST http://localhost:7000/crisis/resolve \
  -H "Content-Type: application/json" \
  -d '{}' | python3 -m json.tool
```

**What to observe:**
- **Resolution timeline** — 10 steps, and YOUR functions are called out by name
- **"what_you_built"** — All 7 functions listed with what they accomplished
- **All services healthy** — The crisis is over

### 9.2 — Executive Summary

```bash
curl -s http://localhost:7000/roi/executive-summary | python3 -m json.tool
```

### 9.3 — Verify All TODOs Done

```bash
curl -s http://localhost:7000/overview | python3 -m json.tool
```

Check `build_progress` — every item should show "DONE".

### 9.4 — Dashboard Review

Return to Grafana at http://localhost:3000. After building all functions and running all commands, you should see data across all 20 panels:

| Row | Panels | Your Contributions |
|-----|--------|--------------------|
| Crisis Overview | Phase, Services, SLO, Resolution % | Pre-built (M0-M1) |
| Telemetry & Detection | Events, Anomaly Score, Confidence, Lead Time | Your correlate_alerts + ensemble_score |
| AI Analysis & Automation | LLM Explanations, RAG, Rollbacks, Policies | Your prompt + policy engine |
| Healing & Resilience | Auto-Resolved, MTTR, Chaos, Cost | Your auto-heal logic |
| Governance & ROI | Security, Compliance, Audit, ROI % | Your audit trail + ROI calculator |

---

## Cleanup

```bash
docker compose down
```

---

## Key Takeaways

| Module | What You Built | Why It Matters |
|--------|---------------|---------------|
| M2 (Data Eng) | `correlate_alerts()` | Collapsed 312 alerts into 3 incidents — without this, teams drown in noise |
| M3 (AI/ML) | `calculate_ensemble_score()` | Combined 3 ML models into one reliable signal — no single model is enough |
| M4 (LLMOps) | `build_incident_prompt()` | Crafted the prompt that makes AI output useful — garbage in, garbage out |
| M5 (Platform) | `evaluate_policies()` | Automated governance checks — no more manual approval bottlenecks |
| M6 (Advanced) | `should_auto_heal()` | The decision that resolved the crisis in 127 seconds instead of 3600 |
| M7 (Security) | `build_audit_entry()` | Tamper-proof logging — every action recorded, hash-chained, compliant |
| M8 (ROI) | `calculate_roi()` | Proved $624K savings to the board — AIOps investment approved |

**You didn't just observe AIOps — you built it.**

Every function you wrote is a real concept used in production AIOps platforms. The difference between this lab and a real system is scale and data — the logic patterns are the same.

**Crisis resolution: 8 minutes 12 seconds**
**Revenue saved: $624,000**
**Functions you built: 7**
**Config changes you made: 2**
**Board verdict: APPROVED**

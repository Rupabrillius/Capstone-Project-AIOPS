"""
Capstone: End-to-End AIOps Platform — SmartDine Peak-Hour Crisis
Lesson 42 — Integrates Modules 0-8 (excluding Lesson 11)
All responses are simulated for educational purposes (mock/offline mode).

LEARNER NOTE: This file contains TODO functions that YOU will implement.
Each TODO function represents a core concept from one of the course modules.
Search for "# === TODO" to find all the functions you need to build.
"""
import os, sys, time, random, json, math, hashlib, traceback, logging
from datetime import datetime, timedelta
from collections import defaultdict, deque
from copy import deepcopy
from flask import Flask, jsonify, request
from prometheus_client import (
    Counter, Histogram, Gauge, Summary,
    generate_latest, CONTENT_TYPE_LATEST,
)

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

@app.errorhandler(Exception)
def handle_exception(e):
    tb = traceback.format_exc()
    logger.error(f"Unhandled exception: {e}\n{tb}")
    return jsonify({"error": str(e), "type": type(e).__name__}), 500

@app.errorhandler(404)
def handle_404(e):
    return jsonify({"error": "Not found", "path": request.path}), 404

@app.errorhandler(405)
def handle_405(e):
    return jsonify({"error": "Method not allowed", "path": request.path, "method": request.method}), 405

logger.info("Capstone gateway: Flask app created, loading configs...")

CRISIS_SCENARIO = {
    "name": "SmartDine Peak-Hour Production Incident",
    "context": (
        "It's Friday 7:15 PM. SmartDine operates 200+ restaurants across 5 cities. "
        "A routine payment-service deployment (change_id=D-4721, version=v2.8.1) "
        "introduced a database connection pool misconfiguration during peak dinner rush. "
        "Within 8 minutes: order processing slowed 4x, kitchen display systems lagged, "
        "payment services failed intermittently, delivery coordination broke, and "
        "300+ alerts fired across 3 monitoring tools. Three teams investigated separately. "
        "Revenue is bleeding at $12K/minute. The CTO needs this resolved NOW."
    ),
    "timeline": {
        "19:15": "Deployment D-4721 rolled out to payment-service",
        "19:18": "First latency spike detected in payment-service (p95: 200ms → 1800ms)",
        "19:20": "Order-service starts timing out on payment calls",
        "19:22": "Kitchen displays lag — 45-second delay on new orders",
        "19:23": "300+ alerts fire across Prometheus, PagerDuty, Datadog",
        "19:25": "Delivery coordination breaks — drivers get stale routing",
        "19:28": "Customer complaints surge — social media mentions spike 800%",
        "19:30": "CTO escalation: 'Fix this in the next 30 minutes or we lose $360K'",
    },
    "services_affected": [
        {"name": "payment-service", "status": "degraded", "cloud": "azure", "error_rate": 0.34},
        {"name": "order-service", "status": "degraded", "cloud": "aws", "error_rate": 0.21},
        {"name": "kitchen-display", "status": "slow", "cloud": "aws", "error_rate": 0.05},
        {"name": "delivery-coordinator", "status": "failing", "cloud": "gcp", "error_rate": 0.18},
        {"name": "menu-service", "status": "healthy", "cloud": "aws", "error_rate": 0.01},
        {"name": "user-service", "status": "healthy", "cloud": "aws", "error_rate": 0.02},
        {"name": "analytics-engine", "status": "healthy", "cloud": "gcp", "error_rate": 0.01},
        {"name": "recommendation-ml", "status": "healthy", "cloud": "gcp", "error_rate": 0.03},
        {"name": "invoice-service", "status": "degraded", "cloud": "azure", "error_rate": 0.12},
    ],
    "modules_contributing": {
        "Module 0-1 (Foundations)": "Telemetry contracts + SLO framework detect the crisis",
        "Module 2 (Data Engineering)": "Data pipelines normalize and correlate 300+ alerts into 1 incident",
        "Module 3 (AI/ML)": "Anomaly detection pinpoints root cause service and deployment",
        "Module 4 (LLMOps)": "LLM explains the incident in plain language + RAG finds past similar incidents",
        "Module 5 (Platform Engineering)": "GitOps rollback + policy-as-code validates the fix",
        "Module 6 (Advanced AIOps)": "Self-healing auto-resolves + chaos testing validates resilience",
        "Module 7 (Security & Governance)": "Compliance audit trail + security scan of the fix",
        "Module 8 (Industry & ROI)": "ROI calculation proves business value of AIOps investment",
    },
}

# ══════════════════════════════════════════════════════════════════════════════
# CONFIGURATION BLOCKS (learner will edit these)
# ══════════════════════════════════════════════════════════════════════════════

ANOMALY_CONFIG = {
    "anomaly_sensitivity": 0.7,
    "ensemble_models": ["statistical", "isolation_forest", "lstm_autoencoder"],
    "detection_window_minutes": 5,
    "min_confidence_threshold": 0.6,
    "multi_modal_fusion": True,
    "seasonal_decomposition": True,
}

PIPELINE_CONFIG = {
    "ingestion_batch_size": 1000,
    "normalization_schema": "opentelemetry_v1",
    "correlation_window_seconds": 300,
    "deduplication_enabled": True,
    "streaming_mode": "micro_batch",
    "data_quality_checks": ["schema_validation", "completeness", "freshness", "uniqueness"],
}

HEALING_CONFIG = {
    "healing_confidence_threshold": 0.90,
    "canary_percentage": 5,
    "max_auto_actions_per_hour": 10,
    "rollback_on_failure": True,
    "knowledge_base_learning": True,
}

LLM_CONFIG = {
    "model": "smartdine-ops-llm-v2",
    "temperature": 0.3,
    "max_tokens": 500,
    "rag_top_k": 5,
    "cache_enabled": True,
    "safety_guardrails": True,
}

PLATFORM_CONFIG = {
    "gitops_enabled": True,
    "progressive_delivery": "canary",
    "canary_steps": [5, 25, 50, 100],
    "policy_as_code_engine": "OPA",
    "golden_path_templates": 12,
    "developer_portal": "backstage",
}

SECURITY_CONFIG = {
    "adversarial_detection_threshold": 0.75,
    "compliance_frameworks": ["SOC2", "GDPR", "AI_ACT", "PCI_DSS"],
    "audit_trail_retention_days": 2555,
    "model_signing_required": True,
}

# ══════════════════════════════════════════════════════════════════════════════
# PROMETHEUS METRICS
# ══════════════════════════════════════════════════════════════════════════════

crisis_phase = Gauge("capstone_crisis_phase", "Current crisis resolution phase (0-5)")
crisis_services_affected = Gauge("capstone_services_affected", "Number of services affected")
crisis_revenue_loss = Gauge("capstone_revenue_loss_dollars", "Estimated revenue loss in dollars")
crisis_resolution_pct = Gauge("capstone_resolution_percent", "Crisis resolution percentage")

telemetry_events_ingested = Counter("capstone_telemetry_events_total", "Total telemetry events ingested")
telemetry_alerts_correlated = Counter("capstone_alerts_correlated_total", "Alerts correlated into incidents")
pipeline_throughput = Gauge("capstone_pipeline_throughput", "Events processed per second")
data_quality_score = Gauge("capstone_data_quality_score", "Data quality score 0-1")

anomaly_score_gauge = Gauge("capstone_anomaly_score", "Current anomaly detection score")
anomaly_detections = Counter("capstone_anomaly_detections_total", "Total anomaly detections")
ml_model_confidence = Gauge("capstone_ml_confidence", "ML model confidence")
prediction_lead_time = Gauge("capstone_prediction_lead_minutes", "Prediction lead time in minutes")

llm_explanations = Counter("capstone_llm_explanations_total", "Total LLM explanations generated")
rag_queries = Counter("capstone_rag_queries_total", "Total RAG queries")
llm_latency = Histogram("capstone_llm_latency_seconds", "LLM response latency")
llm_cache_hits = Counter("capstone_llm_cache_hits_total", "LLM cache hits")

deployments_total = Counter("capstone_deployments_total", "Total deployments tracked")
rollbacks_total = Counter("capstone_rollbacks_total", "Total rollbacks executed")
policy_checks_total = Counter("capstone_policy_checks_total", "Total policy checks")
policy_violations = Counter("capstone_policy_violations_total", "Total policy violations")

healing_events = Counter("capstone_healing_events_total", "Total healing events")
healing_auto_resolved = Counter("capstone_healing_auto_resolved_total", "Auto-resolved incidents")
healing_mttr = Gauge("capstone_healing_mttr_seconds", "Mean time to resolve in seconds")
chaos_experiments = Counter("capstone_chaos_experiments_total", "Total chaos experiments")
cost_savings = Gauge("capstone_cost_savings_monthly", "Monthly cost savings in dollars")

threats_detected = Counter("capstone_threats_detected_total", "Total threats detected")
compliance_score = Gauge("capstone_compliance_score", "Compliance score 0-100")
audit_events = Counter("capstone_audit_events_total", "Total audit trail events")
security_score = Gauge("capstone_security_score", "Overall security score 0-100")

roi_percentage = Gauge("capstone_roi_percentage", "ROI percentage")
revenue_protected = Gauge("capstone_revenue_protected_dollars", "Revenue protected in dollars")
incidents_prevented = Gauge("capstone_incidents_prevented", "Incidents prevented")

slo_availability = Gauge("capstone_slo_availability", "SLO availability percentage")
slo_latency_p95 = Gauge("capstone_slo_latency_p95_ms", "SLO p95 latency in ms")

# ══════════════════════════════════════════════════════════════════════════════
# STATE TRACKING
# ══════════════════════════════════════════════════════════════════════════════

state = {
    "crisis_started": False,
    "phase": 0,
    "alerts_raw": 0,
    "alerts_correlated": 0,
    "anomalies_detected": 0,
    "incidents_explained": 0,
    "rollbacks_executed": 0,
    "healings_performed": 0,
    "chaos_tests_run": 0,
    "compliance_checks_run": 0,
    "audit_log": [],
    "knowledge_base": [],
    "resolution_steps": [],
}


# ══════════════════════════════════════════════════════════════════════════════
# === TODO FUNCTIONS — YOU WILL BUILD THESE ===
# Each function below corresponds to a course module.
# They start as stubs that return None.
# Follow the instructions to implement each one.
# ══════════════════════════════════════════════════════════════════════════════

# === TODO 1 — Module 2 (Data Engineering): Alert Correlation ===
# Collapse hundreds of raw alerts into a small number of correlated incidents.
# This is the "noise collapse" that makes AIOps possible.
#
# Parameters:
#   raw_alerts (int): Total number of raw alerts (e.g., 312)
#   services (dict): Service names mapped to their alert counts
#       Example: {"payment-service": 127, "order-service": 89, ...}
#
# Must return a dict with these keys:
#   "correlated_incidents" (int): Number of correlated incidents (should be 3)
#   "noise_ratio" (str): Ratio string like "104:1"
#   "primary_incident" (dict): With keys "id", "root_service", "change_id",
#       "impact_chain", "correlation_confidence"
#   "secondary_incidents" (list): List of dicts with "id", "description", "severity"
#
# Return None if not yet implemented.
def correlate_alerts(raw_alerts, services):
    return None


# === TODO 2 — Module 3 (AI/ML): Ensemble Anomaly Scoring ===
# Combine scores from multiple ML models into one ensemble score.
# This is how real AIOps systems fuse multiple detection signals.
#
# Parameters:
#   model_scores (list of float): Individual anomaly scores from each model
#       Example: [0.85, 0.79, 0.91]
#   sensitivity (float): Current anomaly sensitivity setting (0.0 to 1.0)
#
# Must return a dict with these keys:
#   "ensemble_score" (float): Weighted average of model_scores, rounded to 4 decimals
#   "is_anomaly" (bool): True if ensemble_score > 0.6
#   "severity" (str): "critical" if score > 0.85, "high" if > 0.7, else "medium"
#   "adjusted_lead_time" (float): 12 + (sensitivity - 0.7) * 30, rounded to 1 decimal
#
# Return None if not yet implemented.
def calculate_ensemble_score(model_scores, sensitivity):
    return None


# === TODO 3 — Module 4 (LLMOps): Incident Prompt Construction ===
# Build a chain-of-thought prompt template for the LLM to analyze an incident.
# Good prompt engineering is the difference between useful and useless AI output.
#
# Parameters:
#   service (str): The affected service name (e.g., "payment-service")
#   change_id (str): The deployment change ID (e.g., "D-4721")
#   metrics_summary (str): Summary of key metrics
#       (e.g., "latency_p95=1800ms, error_rate=34%, pool_usage=98%")
#
# Must return a dict with these keys:
#   "prompt" (str): The full prompt string using chain-of-thought technique.
#       Must include: the service name, change_id, metrics_summary, and
#       the instruction "Analyze step-by-step" somewhere in the prompt.
#   "technique" (str): Must be "chain-of-thought"
#   "guardrails" (list of str): At least 2 safety guardrails
#       (e.g., "Validate referenced services exist", "Check confidence > 0.85")
#
# Return None if not yet implemented.
def build_incident_prompt(service, change_id, metrics_summary):
    return None


# === TODO 4 — Module 5 (Platform Engineering): Policy-as-Code Evaluation ===
# Check whether a deployment action passes all governance policies.
# This is how platforms prevent bad deployments automatically.
#
# Parameters:
#   action (str): The action being validated (e.g., "rollback")
#   service_version (str): The target version (e.g., "v2.7.3")
#   pool_size (int): The connection pool size of the target version (e.g., 100)
#
# Must return a list of dicts, each with keys:
#   "policy" (str): Policy name
#   "result" (str): "PASS" or "FAIL"
#   "detail" (str): Explanation of the result
#
# Must check at least these 4 policies:
#   1. "deployment_has_owner" — always PASS (owner=payments-squad)
#   2. "image_signed" — always PASS (Cosign signature verified)
#   3. "connection_pool_min_50" — PASS if pool_size >= 50, FAIL otherwise
#   4. "resource_limits_set" — always PASS (CPU/memory limits defined)
#
# Return None if not yet implemented.
def evaluate_policies(action, service_version, pool_size):
    return None


# === TODO 5 — Module 6 (Advanced AIOps): Auto-Heal Decision ===
# Decide whether to auto-resolve an incident or escalate to a human.
# This is the core decision that makes self-healing systems work.
#
# Parameters:
#   confidence (float): ML confidence score for the diagnosis (e.g., 0.92)
#   threshold (float): Minimum confidence required for auto-resolution (e.g., 0.90)
#
# Must return a dict with these keys:
#   "decision" (str): "AUTO_EXECUTE" if confidence >= threshold, else "ESCALATE_TO_HUMAN"
#   "auto_resolved" (bool): True if confidence >= threshold
#   "mttr_seconds" (int): 127 if auto-resolved, 3600 if escalated
#   "explanation" (str): Human-readable explanation of the decision
#       Example: "Confidence 0.92 meets threshold 0.90 — auto-executing remediation"
#       or: "Confidence 0.92 below threshold 0.95 — escalating to on-call engineer"
#
# Return None if not yet implemented.
def should_auto_heal(confidence, threshold):
    return None


# === TODO 6 — Module 7 (Security & Governance): Audit Trail Entry ===
# Create a hash-chained audit entry for tamper-proof logging.
# This is how compliance systems prove no one modified the incident record.
#
# Parameters:
#   action (str): What happened (e.g., "rollback_executed")
#   module (str): Which module performed it (e.g., "M5")
#   details (str): Human-readable details
#   previous_hash (str or None): Hash of the previous audit entry (None if first entry)
#
# Must return a dict with these keys:
#   "timestamp" (str): Current UTC time in ISO format with "Z" suffix
#       Use: datetime.utcnow().isoformat() + "Z"
#   "action" (str): The action parameter
#   "module" (str): The module parameter
#   "details" (str): The details parameter
#   "hash" (str): First 16 chars of SHA-256 hash of f"{action}{module}{details}"
#       Use: hashlib.sha256(f"{action}{module}{details}".encode()).hexdigest()[:16]
#   "previous_hash" (str or None): The previous_hash parameter (creates the chain)
#
# Return None if not yet implemented.
def build_audit_entry(action, module, details, previous_hash):
    return None


# === TODO 7 — Module 8 (Industry & ROI): ROI Calculation ===
# Calculate the business return on investment from AIOps.
# This is how you justify the AIOps investment to the board.
#
# Parameters:
#   revenue_per_min (float): Revenue lost per minute during incident (e.g., 12000.0)
#   aiops_minutes (float): Minutes to resolve with AIOps (e.g., 8.0)
#   manual_minutes (float): Minutes to resolve without AIOps (e.g., 60.0)
#   annual_incidents (int): Similar incidents expected per year (e.g., 47)
#   annual_cost (float): Annual cost of AIOps platform (e.g., 850000.0)
#
# Must return a dict with these keys:
#   "savings_this_incident" (float): revenue_per_min * (manual_minutes - aiops_minutes)
#   "annual_savings" (float): savings_this_incident * annual_incidents
#   "roi_percentage" (float): ((annual_savings - annual_cost) / annual_cost) * 100
#       rounded to 1 decimal
#   "payback_days" (int): round(365 * annual_cost / annual_savings)
#
# Return None if not yet implemented.
def calculate_roi(revenue_per_min, aiops_minutes, manual_minutes, annual_incidents, annual_cost):
    return None


# ══════════════════════════════════════════════════════════════════════════════
# INTERNAL HELPERS
# ══════════════════════════════════════════════════════════════════════════════

def _add_audit(action, module, details):
    previous_hash = state["audit_log"][-1]["hash"] if state["audit_log"] else None
    entry = build_audit_entry(action, module, details, previous_hash)
    if entry is None:
        entry = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "action": action,
            "module": module,
            "details": details,
            "hash": "TODO_NOT_IMPLEMENTED",
            "previous_hash": previous_hash,
        }
    state["audit_log"].append(entry)
    audit_events.inc()
    return entry

def _safe_check(fn, *args):
    try:
        return fn(*args) is not None
    except Exception:
        return False

def _count_todos():
    checks = [
        not _safe_check(correlate_alerts, 1, {}),
        not _safe_check(calculate_ensemble_score, [0.5], 0.7),
        not _safe_check(build_incident_prompt, "x", "y", "z"),
        not _safe_check(evaluate_policies, "x", "y", 100),
        not _safe_check(should_auto_heal, 0.9, 0.8),
        not _safe_check(build_audit_entry, "x", "y", "z", None),
        not _safe_check(calculate_roi, 12000, 8, 60, 47, 850000),
    ]
    return sum(checks)

def _build_progress():
    return {
        "edit_1_correlate_alerts": "DONE" if _safe_check(correlate_alerts, 1, {}) else "TODO",
        "edit_2_ensemble_score": "DONE" if _safe_check(calculate_ensemble_score, [0.5], 0.7) else "TODO",
        "edit_3_anomaly_sensitivity": "DONE" if ANOMALY_CONFIG["anomaly_sensitivity"] > 0.7 else "TODO",
        "edit_4_incident_prompt": "DONE" if _safe_check(build_incident_prompt, "x", "y", "z") else "TODO",
        "edit_5_evaluate_policies": "DONE" if _safe_check(evaluate_policies, "x", "y", 100) else "TODO",
        "edit_6_auto_heal": "DONE" if _safe_check(should_auto_heal, 0.9, 0.8) else "TODO",
        "edit_7_healing_threshold": "DONE" if HEALING_CONFIG["healing_confidence_threshold"] < 0.90 else "TODO",
        "edit_8_audit_entry": "DONE" if _safe_check(build_audit_entry, "x", "y", "z", None) else "TODO",
        "edit_9_calculate_roi": "DONE" if _safe_check(calculate_roi, 12000, 8, 60, 47, 850000) else "TODO",
    }

def _todo_response(function_name, edit_number, module, phase, todo_marker):
    return jsonify({
        "status": "TODO — not yet implemented",
        "function": function_name,
        "edit": f"Edit {edit_number}",
        "module": module,
        "phase": phase,
        "message": (
            f"You need to implement the {function_name}() function in main.py. "
            f"See the instructions document, {phase}, Edit {edit_number} for step-by-step guidance."
        ),
        "hint": f"Search for '# === TODO {todo_marker}' in main.py to find the function stub.",
    }), 501

# ══════════════════════════════════════════════════════════════════════════════
# CORE ENDPOINTS (pre-built — no edits needed)
# ══════════════════════════════════════════════════════════════════════════════

@app.route("/health")
def health():
    return jsonify({
        "status": "healthy",
        "service": "SmartDine Capstone AIOps Gateway",
        "module": "capstone",
        "lesson": 42,
        "mode": "mock",
        "todo_functions_remaining": _count_todos(),
    })

@app.route("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}

@app.route("/overview")
def overview():
    return jsonify({
        "capstone": "End-to-End AIOps Platform",
        "scenario": CRISIS_SCENARIO["name"],
        "context": CRISIS_SCENARIO["context"],
        "duration": "60 minutes",
        "modules_integrated": list(CRISIS_SCENARIO["modules_contributing"].keys()),
        "module_roles": CRISIS_SCENARIO["modules_contributing"],
        "build_progress": _build_progress(),
        "current_configs": {
            "anomaly_sensitivity": ANOMALY_CONFIG["anomaly_sensitivity"],
            "healing_confidence_threshold": HEALING_CONFIG["healing_confidence_threshold"],
        },
    })


# ══════════════════════════════════════════════════════════════════════════════
# PHASE 1 — OBSERVE THE CRISIS (Modules 0-1, pre-built)
# ══════════════════════════════════════════════════════════════════════════════

@app.route("/crisis/status")
def crisis_status():
    state["crisis_started"] = True
    state["phase"] = max(state["phase"], 1)
    crisis_phase.set(1)
    crisis_services_affected.set(5)
    crisis_revenue_loss.set(12000 * 15)
    slo_availability.set(96.2)
    slo_latency_p95.set(1800)

    _add_audit("crisis_observed", "M0-M1", "Crisis status viewed — telemetry contracts active")

    return jsonify({
        "crisis": CRISIS_SCENARIO["name"],
        "timestamp": "Friday 19:30 PM",
        "severity": "P1 — CRITICAL",
        "timeline": CRISIS_SCENARIO["timeline"],
        "services_affected": CRISIS_SCENARIO["services_affected"],
        "telemetry_contract": {
            "identity_fields": ["service", "env", "version", "change_id", "owner"],
            "example": {
                "service": "payment-service",
                "env": "prod",
                "version": "v2.8.1",
                "change_id": "D-4721",
                "owner": "payments-squad",
            },
            "why_this_matters": (
                "Without these 5 fields on every log/metric/trace, the 300 alerts "
                "are just noise. WITH them, AIOps can correlate 'what changed' to 'what broke'."
            ),
        },
        "slo_status": {
            "payment_service": {
                "availability_target": "99.9%",
                "current": "96.2%",
                "status": "SLO_BREACHED",
                "error_budget_remaining": "-3.7% (exhausted)",
                "burn_rate": "14x (fast burn alert triggered)",
            },
            "order_service": {
                "availability_target": "99.5%",
                "current": "97.1%",
                "status": "SLO_AT_RISK",
                "error_budget_remaining": "0.4%",
                "burn_rate": "6x (elevated)",
            },
        },
        "raw_alert_count": 312,
        "traditional_approach": {
            "method": "3 teams investigating separately",
            "estimated_resolution": "60+ minutes",
            "estimated_revenue_loss": "$720K+",
        },
        "aiops_approach": {
            "method": "Unified telemetry → ML detection → LLM explanation → auto-remediation",
            "estimated_resolution": "8-12 minutes",
            "estimated_revenue_loss": "$96K-$144K (saving $576K+)",
        },
        "next_step": "Now BUILD the data pipeline! Implement correlate_alerts() in main.py (Edit 1), then POST /telemetry/ingest",
    })


# ══════════════════════════════════════════════════════════════════════════════
# PHASE 2 — BUILD THE DATA PIPELINE (Module 2)
# Uses: correlate_alerts() — TODO 1
# ══════════════════════════════════════════════════════════════════════════════

@app.route("/telemetry/ingest", methods=["POST"])
def telemetry_ingest():
    state["phase"] = max(state["phase"], 1)

    raw_alerts = 312
    state["alerts_raw"] = raw_alerts

    services_generating_alerts = {
        "payment-service": 127, "order-service": 89, "kitchen-display": 34,
        "delivery-coordinator": 42, "invoice-service": 20,
    }

    correlation_result = correlate_alerts(raw_alerts, services_generating_alerts)

    if correlation_result is None:
        return _todo_response("correlate_alerts", 1, "Module 2 (Data Engineering)", "Phase 2", 1)

    correlated_incidents = correlation_result["correlated_incidents"]
    state["alerts_correlated"] = correlated_incidents

    for _ in range(raw_alerts):
        telemetry_events_ingested.inc()
    telemetry_alerts_correlated.inc(correlated_incidents)
    pipeline_throughput.set(raw_alerts / 5.0)
    data_quality_score.set(0.97)

    _add_audit("telemetry_ingested", "M2", f"{raw_alerts} alerts ingested, {correlated_incidents} incidents created")

    events = []
    for svc, count in services_generating_alerts.items():
        events.append({
            "source": svc,
            "alert_count": count,
            "types": random.sample(
                ["latency_spike", "error_rate_high", "timeout", "connection_refused",
                 "memory_pressure", "cpu_spike", "queue_depth", "disk_io"],
                min(4, random.randint(2, 5))
            ),
        })

    return jsonify({
        "module": "Module 2 — Data Engineering",
        "pipeline_stage": "Ingest → Normalize → Correlate → Deduplicate",
        "raw_alerts_received": raw_alerts,
        "alert_sources": events,
        "normalization": {
            "schema": PIPELINE_CONFIG["normalization_schema"],
            "identity_fields_applied": ["service", "env", "version", "change_id", "owner"],
            "enrichment": "Added topology (region, cluster, pod) and trace_id linkage",
        },
        "data_quality": {
            "schema_validation": {"passed": True, "score": 0.98},
            "completeness": {"passed": True, "score": 0.96, "detail": "4% of events missing change_id"},
            "freshness": {"passed": True, "score": 0.99, "detail": "All events within 10s window"},
            "uniqueness": {"passed": True, "score": 0.94, "detail": "6% duplicate alerts deduplicated"},
        },
        "overall_quality_score": 0.97,
        "correlation_result": {
            "raw_alerts": raw_alerts,
            "correlated_incidents": correlated_incidents,
            "noise_collapse_ratio": correlation_result["noise_ratio"],
            "primary_incident": correlation_result["primary_incident"],
            "secondary_incidents": correlation_result["secondary_incidents"],
        },
        "streaming_pipeline": {
            "mode": PIPELINE_CONFIG["streaming_mode"],
            "throughput": f"{raw_alerts / 5.0:.0f} events/sec",
            "latency": "< 2 seconds end-to-end",
            "backpressure": "none",
        },
        "comparison": {
            "without_pipeline": "312 alerts → 3 teams → 60 minutes to find root cause",
            "with_pipeline": f"312 alerts → {correlated_incidents} correlated incidents → root cause in 45 seconds",
        },
        "next_step": "Now BUILD anomaly detection! Implement calculate_ensemble_score() in main.py (Edit 2), then POST /anomaly/detect",
    })


# ══════════════════════════════════════════════════════════════════════════════
# PHASE 3 — BUILD ML DETECTION (Module 3)
# Uses: calculate_ensemble_score() — TODO 2
# ══════════════════════════════════════════════════════════════════════════════

@app.route("/anomaly/detect", methods=["POST"])
def anomaly_detect():
    state["phase"] = max(state["phase"], 1)
    sensitivity = ANOMALY_CONFIG["anomaly_sensitivity"]

    base_score = 0.82
    adjusted_score = min(0.99, base_score + (sensitivity - 0.7) * 0.3)

    model_scores = []
    models_output = []
    for model_name in ANOMALY_CONFIG["ensemble_models"]:
        individual_score = adjusted_score + random.uniform(-0.08, 0.08)
        individual_score = max(0.5, min(0.99, individual_score))
        model_scores.append(individual_score)
        models_output.append({
            "model": model_name,
            "anomaly_score": round(individual_score, 4),
            "features_flagged": random.sample(
                ["latency_p95", "error_rate", "connection_pool_usage", "cpu_utilization",
                 "memory_pressure", "request_queue_depth", "db_query_time", "gc_pause_time"],
                random.randint(2, 4)
            ),
            "confidence": round(individual_score * 0.95, 4),
        })

    ensemble_result = calculate_ensemble_score(model_scores, sensitivity)

    if ensemble_result is None:
        return _todo_response("calculate_ensemble_score", 2, "Module 3 (AI/ML)", "Phase 3", 2)

    state["anomalies_detected"] += 1
    ensemble_score = ensemble_result["ensemble_score"]

    anomaly_score_gauge.set(ensemble_score)
    anomaly_detections.inc()
    ml_model_confidence.set(round(ensemble_score * 0.95, 4))
    prediction_lead_time.set(ensemble_result["adjusted_lead_time"])

    _add_audit("anomaly_detected", "M3", f"Ensemble score {ensemble_score}, sensitivity {sensitivity}")

    return jsonify({
        "module": "Module 3 — AI/ML Operations",
        "detection_type": "Ensemble Anomaly Detection",
        "sensitivity": sensitivity,
        "models": models_output,
        "ensemble_result": {
            "combined_score": ensemble_score,
            "fusion_method": "weighted_average" if ANOMALY_CONFIG["multi_modal_fusion"] else "majority_vote",
            "is_anomaly": ensemble_result["is_anomaly"],
            "severity": ensemble_result["severity"],
        },
        "root_cause_analysis": {
            "primary_indicator": "connection_pool_usage at 98% (normal: 30-60%)",
            "secondary_indicators": [
                "db_query_time increased 4x after deployment D-4721",
                "error_rate jumped from 0.2% to 34% in payment-service",
                "cascade detected: payment → order → kitchen → delivery",
            ],
            "change_correlation": {
                "change_id": "D-4721",
                "service": "payment-service",
                "version": "v2.8.1",
                "deployed_at": "19:15",
                "anomaly_started": "19:18 (3 minutes after deployment)",
                "correlation_confidence": 0.94,
            },
        },
        "prediction": {
            "time_series_forecast": "Without intervention, payment-service will be fully down by 19:45",
            "lead_time_minutes": ensemble_result["adjusted_lead_time"],
            "recommended_action": "Immediate rollback of D-4721 to v2.7.3",
        },
        "sensitivity_impact": {
            "current_sensitivity": sensitivity,
            "if_0.7": "Detects crisis at 19:22 (7 min after deployment)",
            "if_0.9": "Detects crisis at 19:19 (4 min after deployment — 3 min faster)",
            "recommendation": "Higher sensitivity catches weaker early signals but may increase false positives by ~5%",
        },
        "next_step": "Now BUILD the AI explainer! Implement build_incident_prompt() in main.py (Edit 4), then POST /incident/explain",
    })

@app.route("/anomaly/predict", methods=["POST"])
def anomaly_predict():
    sensitivity = ANOMALY_CONFIG["anomaly_sensitivity"]
    lead_time = round(12 + (sensitivity - 0.7) * 30, 1)
    prediction_lead_time.set(lead_time)

    return jsonify({
        "module": "Module 3 — Time-Series Forecasting",
        "forecast_horizon": "Next 30 minutes",
        "predictions": [
            {
                "metric": "payment_service_latency_p95",
                "current_value": 1800,
                "predicted_values": {
                    "+5min": 2400 if sensitivity < 0.8 else 2100,
                    "+10min": 3800 if sensitivity < 0.8 else 3200,
                    "+15min": "SERVICE_DOWN" if sensitivity < 0.8 else 4500,
                    "+30min": "SERVICE_DOWN",
                },
                "unit": "milliseconds",
            },
            {
                "metric": "order_service_error_rate",
                "current_value": 0.21,
                "predicted_values": {
                    "+5min": 0.35,
                    "+10min": 0.52,
                    "+15min": 0.71,
                    "+30min": 0.89,
                },
                "unit": "ratio",
            },
        ],
        "cascade_prediction": {
            "services_at_risk": ["menu-service", "user-service", "recommendation-ml"],
            "estimated_time_to_full_cascade": "22 minutes without intervention",
            "revenue_impact_forecast": "$12K/min → $18K/min as more services degrade",
        },
        "seasonal_context": {
            "is_peak_hour": True,
            "historical_pattern": "Friday 7-9 PM is highest traffic window (2.3x average)",
            "seasonal_decomposition": "Current anomaly is NOT seasonal — this is a real incident",
        },
        "lead_time_minutes": lead_time,
    })

@app.route("/ml/model-status")
def ml_model_status():
    return jsonify({
        "module": "Module 3 — MLOps & Model Governance",
        "model_registry": [
            {
                "name": "anomaly-detector-v3.2",
                "stage": "production",
                "accuracy": 0.94,
                "deployed_at": "2024-01-10",
                "a_b_test": {"status": "active", "vs": "v3.1", "improvement": "+12% recall"},
                "governance": {"bias_check": "passed", "explainability": "SHAP enabled", "audit_trail": True},
            },
            {
                "name": "cascade-predictor-v2.1",
                "stage": "production",
                "accuracy": 0.91,
                "deployed_at": "2024-01-08",
                "governance": {"bias_check": "passed", "explainability": "feature importance", "audit_trail": True},
            },
            {
                "name": "auto-scaler-rl-v1.4",
                "stage": "canary",
                "accuracy": 0.88,
                "deployed_at": "2024-01-12",
                "canary_traffic": "10%",
                "governance": {"bias_check": "N/A", "explainability": "reward function logged", "audit_trail": True},
            },
        ],
        "responsible_ai": {
            "fairness_metrics": "All models pass disparate impact ratio >= 0.80",
            "explainability": "SHAP values available for all classification models",
            "model_cards": "Published for all production models",
            "bias_detection": "Automated monthly scans — no violations found",
        },
    })


# ══════════════════════════════════════════════════════════════════════════════
# PHASE 4 — BUILD AI EXPLANATION (Module 4)
# Uses: build_incident_prompt() — TODO 3
# ══════════════════════════════════════════════════════════════════════════════

@app.route("/incident/explain", methods=["POST"])
def incident_explain():
    state["phase"] = max(state["phase"], 2)

    prompt_result = build_incident_prompt(
        service="payment-service",
        change_id="D-4721",
        metrics_summary="latency_p95=1800ms, error_rate=34%, pool_usage=98%",
    )

    if prompt_result is None:
        return _todo_response("build_incident_prompt", 4, "Module 4 (LLMOps)", "Phase 4", 3)

    state["incidents_explained"] += 1

    start = time.time()
    time.sleep(0.05)
    latency = time.time() - start

    llm_explanations.inc()
    llm_latency.observe(latency)
    llm_cache_hits.inc()

    _add_audit("incident_explained", "M4", "LLM generated root cause explanation")

    return jsonify({
        "module": "Module 4 — LLMOps & Generative AI",
        "incident_id": "INC-2024-4721",
        "llm_model": LLM_CONFIG["model"],
        "explanation": {
            "summary": (
                "Payment-service deployment D-4721 (v2.8.1) introduced a database connection pool "
                "misconfiguration. The new version reduced max_connections from 100 to 10, causing "
                "connection exhaustion under peak dinner traffic (2.3x normal). This cascaded to "
                "order-service (payment timeouts), kitchen-display (order queue backlog), and "
                "delivery-coordinator (stale state from failed order updates)."
            ),
            "root_cause": "Database connection pool reduced from 100 to 10 in payment-service v2.8.1 config",
            "impact_chain": [
                "1. payment-service: connection pool exhausted → 34% error rate",
                "2. order-service: payment API timeouts → 21% failures",
                "3. kitchen-display: order queue backlog → 45-second display lag",
                "4. delivery-coordinator: stale order state → incorrect driver routing",
                "5. invoice-service: missing payment confirmations → 12% generation failures",
            ],
            "recommended_fix": "Rollback payment-service to v2.7.3 (previous stable version)",
            "prevention": "Add connection pool bounds validation to deployment policy-as-code checks",
        },
        "prompt_engineering": {
            "your_prompt": prompt_result["prompt"],
            "technique": prompt_result["technique"],
            "guardrails": prompt_result["guardrails"],
        },
        "cache_status": {
            "similar_incident_found": True,
            "cache_key": "payment-service:connection_pool:deployment",
            "savings": "Avoided redundant LLM call — 200ms saved, $0.02 inference cost saved",
        },
        "response_latency_ms": round(latency * 1000, 1),
        "next_step": "Run POST /incident/rag-query to search the knowledge base, then build policy checks (Edit 5)",
    })

@app.route("/incident/rag-query", methods=["POST"])
def incident_rag_query():
    rag_queries.inc()

    body = request.get_json(silent=True) or {}
    query = body.get("query", "connection pool exhaustion during peak traffic")

    _add_audit("rag_queried", "M4", f"Knowledge base searched: '{query}'")

    return jsonify({
        "module": "Module 4 — RAG Knowledge Management",
        "query": query,
        "rag_pipeline": {
            "step_1": "Query embedded using sentence-transformer model",
            "step_2": f"Top-{LLM_CONFIG['rag_top_k']} documents retrieved from vector store",
            "step_3": "Retrieved context injected into LLM prompt",
            "step_4": "LLM generates grounded answer (no hallucination)",
        },
        "results": [
            {
                "rank": 1,
                "source": "INC-2023-3891 — Payment DB Pool Exhaustion (March 2023)",
                "relevance_score": 0.94,
                "summary": "Similar incident caused by config change reducing pool size. Resolved by rollback + adding pool size validation policy.",
                "resolution_time": "12 minutes",
                "key_learning": "Added pre-deploy check: connection_pool_max >= 50 for production",
            },
            {
                "rank": 2,
                "source": "INC-2023-2104 — Order Service Cascade (January 2023)",
                "relevance_score": 0.87,
                "summary": "Payment service degradation cascaded to order processing. Circuit breaker was not configured.",
                "resolution_time": "45 minutes (manual)",
                "key_learning": "Implemented circuit breakers between payment and order services",
            },
            {
                "rank": 3,
                "source": "Runbook: Payment Service Recovery",
                "relevance_score": 0.82,
                "summary": "Standard operating procedure for payment service incidents. Step 1: Check connection pool. Step 2: Verify recent deployments. Step 3: Rollback if config change detected.",
            },
        ],
        "grounded_answer": (
            "Based on 3 similar past incidents, the recommended resolution is: "
            "1) Immediate rollback of D-4721 to v2.7.3, "
            "2) Verify connection pool returns to 100, "
            "3) Add policy-as-code check for pool_size >= 50. "
            "Expected resolution time: 8-12 minutes (vs 45 minutes in INC-2023-2104 before AIOps)."
        ),
        "next_step": "Run POST /incident/classify, then build policy-as-code (Edit 5)",
    })

@app.route("/incident/classify", methods=["POST"])
def incident_classify():
    llm_explanations.inc()

    return jsonify({
        "module": "Module 4 — Prompt-Engineered Classification",
        "incident_id": "INC-2024-4721",
        "classification": {
            "category": "Configuration Change — Resource Limits",
            "severity": "P1 — Critical",
            "blast_radius": "4 services directly affected, 1 indirectly",
            "customer_impact": "High — payment failures visible to end users",
            "business_impact": "$12K/minute revenue loss during peak hours",
        },
        "prompt_technique": "Few-shot classification with chain-of-thought reasoning",
        "confidence": 0.96,
        "auto_actions_recommended": [
            {"action": "rollback", "target": "payment-service", "confidence": 0.94},
            {"action": "circuit_breaker", "target": "order-service→payment-service", "confidence": 0.91},
            {"action": "scale_up", "target": "order-service", "confidence": 0.78},
        ],
        "next_step": "Now BUILD the policy engine! Implement evaluate_policies() in main.py (Edit 5)",
    })


# ══════════════════════════════════════════════════════════════════════════════
# PHASE 5 — BUILD POLICY ENGINE (Module 5)
# Uses: evaluate_policies() — TODO 4
# ══════════════════════════════════════════════════════════════════════════════

@app.route("/platform/deploy-status")
def platform_deploy_status():
    deployments_total.inc()

    return jsonify({
        "module": "Module 5 — Platform Engineering",
        "gitops_status": {
            "engine": "Argo CD",
            "repo": "github.com/smartdine/k8s-manifests",
            "sync_status": "OUT_OF_SYNC",
            "reason": "Deployment D-4721 caused SLO breach — rollback pending",
        },
        "recent_deployments": [
            {
                "change_id": "D-4721",
                "service": "payment-service",
                "version": "v2.8.1",
                "status": "DEPLOYED — CAUSING_INCIDENT",
                "deployed_at": "19:15",
                "deployed_by": "ci-pipeline",
                "rollout_strategy": "canary",
                "canary_percentage": 100,
            },
            {
                "change_id": "D-4720",
                "service": "menu-service",
                "version": "v3.1.0",
                "status": "HEALTHY",
                "deployed_at": "18:30",
                "deployed_by": "ci-pipeline",
            },
        ],
        "golden_path": {
            "templates_available": PLATFORM_CONFIG["golden_path_templates"],
            "adoption_rate": "87%",
            "services_using_golden_path": 42,
            "services_total": 48,
        },
    })

@app.route("/platform/rollback", methods=["POST"])
def platform_rollback():
    state["phase"] = max(state["phase"], 3)
    state["rollbacks_executed"] += 1
    rollbacks_total.inc()

    _add_audit("rollback_executed", "M5", "payment-service rolled back from v2.8.1 to v2.7.3")

    return jsonify({
        "module": "Module 5 — Progressive Delivery & Rollback",
        "action": "ROLLBACK",
        "service": "payment-service",
        "from_version": "v2.8.1",
        "to_version": "v2.7.3",
        "change_id": "D-4721",
        "rollback_strategy": {
            "type": "progressive",
            "steps": [
                {"step": 1, "action": "Halt canary progression", "status": "completed"},
                {"step": 2, "action": "Route 100% traffic to v2.7.3", "status": "completed"},
                {"step": 3, "action": "Verify health checks pass", "status": "completed"},
                {"step": 4, "action": "Confirm SLO recovery", "status": "completed"},
            ],
            "total_time_seconds": 47,
        },
        "gitops_record": {
            "commit": "abc1234 — Revert: rollback payment-service to v2.7.3",
            "author": "aiops-automation",
            "approved_by": "policy-as-code (auto-approved: SLO breach + high confidence rollback)",
        },
        "post_rollback_metrics": {
            "payment_service_error_rate": "34% → 0.2% (recovered)",
            "payment_service_latency_p95": "1800ms → 45ms (recovered)",
            "order_service_error_rate": "21% → 0.3% (recovering)",
            "kitchen_display_lag": "45s → 2s (recovering)",
        },
        "comparison": {
            "manual_rollback": "3 approvals, 2 Slack threads, 40+ minutes",
            "gitops_rollback": "Auto-approved by policy, 47 seconds total",
        },
        "next_step": "Now validate with YOUR policy engine! POST /platform/policy-check",
    })

@app.route("/platform/policy-check", methods=["POST"])
def platform_policy_check():
    body = request.get_json(silent=True) or {}
    action = body.get("action", "rollback")

    policy_results = evaluate_policies(
        action=action,
        service_version="v2.7.3",
        pool_size=100,
    )

    if policy_results is None:
        return _todo_response("evaluate_policies", 5, "Module 5 (Platform Engineering)", "Phase 5", 4)

    policy_checks_total.inc()

    violations = sum(1 for p in policy_results if p["result"] == "FAIL")
    if violations > 0:
        policy_violations.inc(violations)

    _add_audit("policy_checked", "M5", f"Policy-as-code validated {action}: {len(policy_results)} checks, {violations} violations")

    return jsonify({
        "module": "Module 5 — Infrastructure as Code & Policy-as-Code",
        "engine": PLATFORM_CONFIG["policy_as_code_engine"],
        "action_validated": action,
        "policy_results": policy_results,
        "overall": "ALL_POLICIES_PASSED" if violations == 0 else f"{violations} VIOLATION(S)",
        "violations": violations,
        "new_policy_recommendation": {
            "name": "connection_pool_bounds",
            "rule": "deny if connection_pool_max < 50 for production deployments",
            "reason": "Would have prevented this incident — D-4721 set pool to 10",
            "status": "RECOMMENDED — add to golden path template",
        },
        "next_step": "Now BUILD self-healing! Implement should_auto_heal() in main.py (Edit 6), then POST /healing/auto-resolve",
    })


# ══════════════════════════════════════════════════════════════════════════════
# PHASE 6 — BUILD SELF-HEALING (Module 6)
# Uses: should_auto_heal() — TODO 5
# ══════════════════════════════════════════════════════════════════════════════

@app.route("/healing/auto-resolve", methods=["POST"])
def healing_auto_resolve():
    state["phase"] = max(state["phase"], 4)
    threshold = HEALING_CONFIG["healing_confidence_threshold"]

    incident_confidence = 0.92

    heal_result = should_auto_heal(incident_confidence, threshold)

    if heal_result is None:
        return _todo_response("should_auto_heal", 6, "Module 6 (Advanced AIOps)", "Phase 6", 5)

    state["healings_performed"] += 1
    auto_resolved = heal_result["auto_resolved"]

    healing_events.inc()
    if auto_resolved:
        healing_auto_resolved.inc()
    healing_mttr.set(heal_result["mttr_seconds"])
    crisis_resolution_pct.set(75 if auto_resolved else 30)

    _add_audit("healing_attempted", "M6", heal_result["explanation"])

    return jsonify({
        "module": "Module 6 — Autonomous Healing",
        "incident_id": "INC-2024-4721",
        "diagnosis": {
            "root_cause": "Connection pool exhaustion in payment-service v2.8.1",
            "confidence": incident_confidence,
            "threshold": threshold,
            "decision": heal_result["decision"],
        },
        "healing_action": {
            "type": "rollback + connection_pool_reset",
            "steps": [
                {"step": "Rollback payment-service to v2.7.3", "status": "completed", "time_seconds": 47},
                {"step": "Reset connection pool to 100", "status": "completed", "time_seconds": 5},
                {"step": "Canary test (1% traffic)", "status": "passed", "time_seconds": 30},
                {"step": "Full traffic restoration", "status": "completed", "time_seconds": 15},
                {"step": "SLO recovery verification", "status": "passed", "time_seconds": 30},
            ],
            "total_mttr_seconds": heal_result["mttr_seconds"],
            "auto_resolved": auto_resolved,
        },
        "knowledge_base_update": {
            "pattern_learned": "connection_pool_reduction → cascade_failure",
            "future_action": "Auto-rollback with 0.95 confidence for similar incidents",
        },
        "comparison": {
            "without_healing": "75 minutes average MTTR, manual investigation",
            "with_healing": f"{heal_result['mttr_seconds']} seconds MTTR" if auto_resolved else "Escalated — threshold too high",
            "improvement": "97% faster resolution" if auto_resolved else "Escalated — lower the threshold",
        },
        "threshold_impact": {
            "current_threshold": threshold,
            "incident_confidence": incident_confidence,
            "if_0.90": "Auto-resolved (0.92 >= 0.90)",
            "if_0.80": "Auto-resolved (0.92 >= 0.80)",
            "recommendation": "Lower to 0.80 for faster auto-resolution during peak hours",
        },
        "next_step": "Run POST /chaos/test to verify the fix, then build the audit trail (Edit 8)",
    })

@app.route("/chaos/test", methods=["POST"])
def chaos_test():
    state["chaos_tests_run"] += 1
    chaos_experiments.inc()

    body = request.get_json(silent=True) or {}
    experiment_type = body.get("type", "pod_failure")

    experiments = {
        "pod_failure": {
            "hypothesis": "If a payment-service pod crashes, traffic reroutes to healthy pods within 5 seconds",
            "steady_state_before": {"latency_p95": 45, "error_rate": 0.002, "throughput": 1200},
            "injection": "Killed 1 of 3 payment-service pods",
            "steady_state_after": {"latency_p95": 52, "error_rate": 0.003, "throughput": 1180},
            "verdict": "PASS",
            "recovery_time_seconds": 3.2,
        },
        "connection_pool_exhaustion": {
            "hypothesis": "If connection pool drops to 10, circuit breaker activates within 10 seconds",
            "steady_state_before": {"latency_p95": 45, "error_rate": 0.002, "connections_active": 30},
            "injection": "Reduced connection pool from 100 to 10",
            "steady_state_after": {"latency_p95": 120, "error_rate": 0.01, "circuit_breaker": "OPEN"},
            "verdict": "PASS",
            "recovery_time_seconds": 8.1,
            "note": "Circuit breaker now prevents cascade — this incident won't repeat",
        },
        "region_failover": {
            "hypothesis": "If us-east region fails, traffic shifts to us-west within 15 seconds",
            "steady_state_before": {"latency_p95": 45, "region": "us-east", "availability": 99.99},
            "injection": "Simulated us-east region outage",
            "steady_state_after": {"latency_p95": 68, "region": "us-west", "availability": 99.95},
            "verdict": "PASS",
            "recovery_time_seconds": 11.4,
        },
    }

    result = experiments.get(experiment_type, experiments["pod_failure"])

    _add_audit("chaos_tested", "M6", f"Chaos experiment '{experiment_type}' — {result['verdict']}")

    return jsonify({
        "module": "Module 6 — Chaos Engineering",
        "experiment_type": experiment_type,
        "available_experiments": list(experiments.keys()),
        "result": result,
        "resilience_score": round(85 + state["chaos_tests_run"] * 2.5, 1),
        "weaknesses_found": 0 if result["verdict"] == "PASS" else 1,
        "post_incident_validation": (
            "This chaos test confirms the rollback fix is stable. "
            "The circuit breaker now prevents the cascade pattern from INC-2024-4721."
        ),
        "next_step": "Now BUILD the audit trail! Implement build_audit_entry() in main.py (Edit 8)",
    })

@app.route("/cost/optimize", methods=["POST"])
def cost_optimize():
    cost_savings.set(4200)

    _add_audit("cost_analyzed", "M6", "FinOps analysis completed")

    return jsonify({
        "module": "Module 6 — FinOps & Cost Optimization",
        "incident_cost_analysis": {
            "revenue_lost_during_incident": "$180K (15 minutes at $12K/min)",
            "revenue_saved_by_aiops": "$540K (avoided 45 additional minutes of outage)",
            "engineering_cost_saved": "$15K (avoided 3 teams × 5 engineers × 2 hours × $500/hr)",
            "total_savings_this_incident": "$555K",
        },
        "infrastructure_optimization": {
            "current_monthly_spend": "$45,000",
            "waste_identified": "$12,600 (28%)",
            "optimizations": [
                {"type": "rightsize", "target": "analytics-engine", "savings": "$3,200/mo", "risk": "low"},
                {"type": "spot_instances", "target": "recommendation-ml batch jobs", "savings": "$4,800/mo", "risk": "medium"},
                {"type": "schedule_idle", "target": "staging environments (nights/weekends)", "savings": "$2,100/mo", "risk": "none"},
                {"type": "reserved_capacity", "target": "core payment/order services", "savings": "$2,500/mo", "risk": "low"},
            ],
            "total_monthly_savings": "$12,600",
            "annual_savings": "$151,200",
        },
    })


# ══════════════════════════════════════════════════════════════════════════════
# PHASE 7 — BUILD AUDIT TRAIL (Module 7)
# Uses: build_audit_entry() — TODO 6
# ══════════════════════════════════════════════════════════════════════════════

@app.route("/security/scan", methods=["POST"])
def security_scan():
    threats_detected.inc()
    security_score.set(92)

    body = request.get_json(silent=True) or {}
    scan_type = body.get("type", "post_incident")

    _add_audit("security_scanned", "M7", f"Security scan: {scan_type}")

    return jsonify({
        "module": "Module 7 — AI Security & Threat Detection",
        "scan_type": scan_type,
        "deployment_security": {
            "change_id": "D-4721",
            "checks": [
                {"check": "Adversarial input detection", "result": "CLEAN", "score": 0.02},
                {"check": "Model extraction attempt", "result": "NONE_DETECTED", "confidence": 0.98},
                {"check": "Data poisoning indicators", "result": "CLEAN", "score": 0.01},
                {"check": "Supply chain integrity", "result": "VERIFIED", "detail": "Image signed, SBOM clean"},
            ],
        },
        "incident_security_review": {
            "was_this_an_attack": False,
            "classification": "Accidental misconfiguration (not malicious)",
            "evidence": "Change D-4721 was made by authenticated CI pipeline, code review approved",
            "recommendation": "No security escalation needed — add config validation to prevent recurrence",
        },
        "model_security": {
            "models_monitored": 4,
            "adversarial_detection_threshold": SECURITY_CONFIG["adversarial_detection_threshold"],
            "overall_security_score": 92,
            "vulnerabilities": 0,
        },
    })

@app.route("/compliance/check", methods=["POST"])
def compliance_check():
    state["compliance_checks_run"] += 1
    compliance_score.set(94)
    policy_checks_total.inc()

    body = request.get_json(silent=True) or {}
    framework = body.get("framework", "all")

    _add_audit("compliance_checked", "M7", f"Compliance scan: {framework}")

    frameworks = {
        "SOC2": {
            "score": 96,
            "policies_checked": 12,
            "passed": 12,
            "violations": 0,
            "key_controls": ["Change management logged", "Access controls verified", "Incident response documented"],
        },
        "GDPR": {
            "score": 94,
            "policies_checked": 8,
            "passed": 8,
            "violations": 0,
            "key_controls": ["Data minimization", "Right to erasure supported", "Processing lawfulness verified"],
        },
        "AI_ACT": {
            "score": 91,
            "policies_checked": 10,
            "passed": 9,
            "violations": 1,
            "violation_detail": "Model card for auto-scaler-rl-v1.4 incomplete (canary stage — acceptable)",
            "key_controls": ["High-risk AI transparency", "Bias testing documented", "Human oversight enabled"],
        },
        "PCI_DSS": {
            "score": 98,
            "policies_checked": 15,
            "passed": 15,
            "violations": 0,
            "key_controls": ["Payment data encrypted", "Access logged", "Vulnerability scans current"],
        },
    }

    if framework != "all":
        results = {framework: frameworks.get(framework, frameworks["SOC2"])}
    else:
        results = frameworks

    overall = round(sum(f["score"] for f in results.values()) / len(results), 1)

    return jsonify({
        "module": "Module 7 — Compliance Automation & Audit",
        "scan_scope": framework,
        "overall_compliance_score": overall,
        "frameworks": results,
        "incident_compliance": {
            "incident_id": "INC-2024-4721",
            "automated_response_documented": True,
            "rollback_evidence_attached": True,
            "audit_trail_integrity": "VALID" if build_audit_entry("test", "test", "test", None) is not None else "TODO — implement build_audit_entry first",
            "entries_count": len(state["audit_log"]),
        },
        "comparison": {
            "manual_audit": "160 hours/quarter, $32,000 cost, 5% coverage",
            "automated_audit": "2 hours/quarter, $400 cost, 100% coverage",
            "savings": "$126,400/year",
        },
    })

@app.route("/audit/trail")
def audit_trail():
    has_real_hashes = any(e.get("hash") != "TODO_NOT_IMPLEMENTED" for e in state["audit_log"])

    return jsonify({
        "module": "Module 7 — Immutable Audit Trail",
        "chain_integrity": "VALID" if has_real_hashes else "INCOMPLETE — implement build_audit_entry() to enable hash chaining",
        "total_entries": len(state["audit_log"]),
        "entries": state["audit_log"][-20:],
        "retention_policy": f"{SECURITY_CONFIG['audit_trail_retention_days']} days (7 years)",
        "tamper_detection": "Each entry hash-linked to previous — any modification breaks the chain",
        "hash_chain_status": "Active — entries are cryptographically linked" if has_real_hashes else "Inactive — build_audit_entry() not yet implemented",
        "regulatory_compliance": {
            "SOC2": "Audit trail meets Section 3 (Security) requirements",
            "GDPR": "Processing activities logged per Article 30",
            "AI_ACT": "Automated decision audit trail per Article 14",
        },
    })


# ══════════════════════════════════════════════════════════════════════════════
# PHASE 8 — BUILD ROI CALCULATOR (Module 8)
# Uses: calculate_roi() — TODO 7
# ══════════════════════════════════════════════════════════════════════════════

@app.route("/roi/calculate", methods=["POST"])
def roi_calculate():
    state["phase"] = max(state["phase"], 5)

    roi_result = calculate_roi(
        revenue_per_min=12000.0,
        aiops_minutes=8.0,
        manual_minutes=60.0,
        annual_incidents=47,
        annual_cost=850000.0,
    )

    if roi_result is None:
        return _todo_response("calculate_roi", 9, "Module 8 (Industry & ROI)", "Phase 8", 7)

    roi_percentage.set(roi_result["roi_percentage"])
    revenue_protected.set(roi_result["savings_this_incident"])
    incidents_prevented.set(47)
    crisis_resolution_pct.set(100)
    slo_availability.set(99.92)
    slo_latency_p95.set(45)

    _add_audit("roi_calculated", "M8", f"ROI: {roi_result['roi_percentage']}%")

    return jsonify({
        "module": "Module 8 — ROI Measurement & Business Value",
        "incident_roi": {
            "incident_id": "INC-2024-4721",
            "without_aiops": {
                "resolution_time": "60+ minutes",
                "revenue_lost": f"${12000 * 60:,.0f}",
                "engineering_hours": "30 person-hours (3 teams × 5 people × 2 hours)",
            },
            "with_aiops": {
                "resolution_time": "8 minutes (detection to recovery)",
                "revenue_lost": f"${12000 * 8:,.0f}",
                "engineering_hours": "0.5 person-hours (automated)",
            },
            "savings_this_incident": f"${roi_result['savings_this_incident']:,.0f}",
        },
        "annual_projection": {
            "similar_incidents_per_year": 47,
            "annual_savings": f"${roi_result['annual_savings']:,.0f}",
            "annual_cost": "$850,000",
            "roi_percentage": f"{roi_result['roi_percentage']}%",
            "payback_days": roi_result["payback_days"],
        },
        "your_calculation": roi_result,
        "next_step": "Run POST /crisis/resolve to complete the capstone!",
    })

@app.route("/roi/executive-summary")
def roi_executive_summary():
    return jsonify({
        "module": "Module 8 — Executive Summary for Board",
        "title": "SmartDine AIOps Investment — Board Report",
        "crisis_resolved": {
            "incident": "Peak-hour cascading failure (Friday 7:15 PM)",
            "traditional_outcome": "60+ minutes downtime, $720K+ lost, customer trust damaged",
            "aiops_outcome": "8-minute resolution, $96K impact, customers barely noticed",
            "improvement": "87% faster, $624K saved in a single incident",
        },
        "how_each_module_contributed": {
            "step_1": "Foundations (M0-M1): Telemetry contracts ensured every alert carried service/version/change context",
            "step_2": "Data Engineering (M2): 312 raw alerts collapsed into 3 correlated incidents in 45 seconds",
            "step_3": "AI/ML (M3): Ensemble ML detected root cause with 0.94 confidence, 3 min after deployment",
            "step_4": "LLMOps (M4): AI explained 'connection pool reduced from 100 to 10 in v2.8.1' in plain English",
            "step_5": "Platform (M5): GitOps rollback executed in 47 seconds, policy-as-code approved automatically",
            "step_6": "Advanced AIOps (M6): Self-healing resolved without human intervention; chaos test confirmed fix",
            "step_7": "Security (M7): Full audit trail recorded; compliance verified across SOC2/GDPR/AI Act/PCI-DSS",
            "step_8": "Business Value (M8): ROI proven — board recommendation: APPROVE",
        },
        "board_recommendation": "APPROVE — AIOps platform investment delivers proven, measurable ROI",
        "your_lab_stats": {
            "anomalies_detected": state["anomalies_detected"],
            "incidents_explained": state["incidents_explained"],
            "rollbacks_executed": state["rollbacks_executed"],
            "healings_performed": state["healings_performed"],
            "chaos_tests_run": state["chaos_tests_run"],
            "compliance_checks_run": state["compliance_checks_run"],
            "audit_trail_entries": len(state["audit_log"]),
        },
        "learner_achievement": (
            "You BUILT the entire AIOps stack — from alert correlation to ROI calculation — "
            "and used it to stabilize SmartDine during a peak-hour production crisis. "
            "Every function you wrote contributed. Every action was recorded."
        ),
    })

@app.route("/crisis/resolve", methods=["POST"])
def crisis_resolve():
    state["phase"] = 5
    crisis_phase.set(5)
    crisis_services_affected.set(0)
    crisis_revenue_loss.set(96000)
    crisis_resolution_pct.set(100)
    slo_availability.set(99.92)
    slo_latency_p95.set(45)

    _add_audit("crisis_resolved", "CAPSTONE", "Full crisis resolution confirmed")

    return jsonify({
        "status": "CRISIS RESOLVED",
        "incident_id": "INC-2024-4721",
        "total_resolution_time": "8 minutes 12 seconds",
        "resolution_timeline": [
            {"time": "19:15", "event": "Deployment D-4721 rolled out", "module": "trigger"},
            {"time": "19:18", "event": "YOUR data pipeline detected anomaly (3 min)", "module": "M2 — your correlate_alerts()"},
            {"time": "19:18:45", "event": "YOUR ML scored it as critical anomaly", "module": "M3 — your calculate_ensemble_score()"},
            {"time": "19:19", "event": "YOUR prompt helped LLM explain root cause", "module": "M4 — your build_incident_prompt()"},
            {"time": "19:20", "event": "Automated rollback initiated via GitOps", "module": "M5 — pre-built rollback"},
            {"time": "19:20:47", "event": "YOUR policy engine validated the fix", "module": "M5 — your evaluate_policies()"},
            {"time": "19:21", "event": "YOUR self-healing logic auto-resolved the incident", "module": "M6 — your should_auto_heal()"},
            {"time": "19:22", "event": "Chaos test confirmed fix stability", "module": "M6 — pre-built chaos test"},
            {"time": "19:23", "event": "YOUR audit trail recorded everything", "module": "M7 — your build_audit_entry()"},
            {"time": "19:23:12", "event": "YOUR ROI calculation proved the business value", "module": "M8 — your calculate_roi()"},
        ],
        "what_you_built": [
            "correlate_alerts() — collapsed 312 alerts into 3 incidents",
            "calculate_ensemble_score() — combined 3 ML models into one detection signal",
            "build_incident_prompt() — crafted the prompt that made AI useful",
            "evaluate_policies() — automated governance checks",
            "should_auto_heal() — the decision that resolved the crisis without humans",
            "build_audit_entry() — tamper-proof compliance logging",
            "calculate_roi() — proved $624K savings to the board",
        ],
        "services_status": {
            "payment-service": "healthy (v2.7.3)",
            "order-service": "healthy",
            "kitchen-display": "healthy",
            "delivery-coordinator": "healthy",
            "invoice-service": "healthy",
        },
        "business_impact": {
            "revenue_lost": "$96,000 (8 minutes at $12K/min)",
            "revenue_saved": "$624,000 (vs 60+ minute manual resolution)",
            "customer_impact": "Minimal — 94% of orders processed successfully during incident",
        },
    })


# ══════════════════════════════════════════════════════════════════════════════
# STARTUP
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 7000))
    logger.info(f"Capstone AIOps Gateway starting on port {port}")
    logger.info(f"Anomaly sensitivity: {ANOMALY_CONFIG['anomaly_sensitivity']}")
    logger.info(f"Healing threshold: {HEALING_CONFIG['healing_confidence_threshold']}")
    logger.info("TODO functions: implement 7 functions + 2 config edits to build the full AIOps stack")
    app.run(host="0.0.0.0", port=port, debug=False)

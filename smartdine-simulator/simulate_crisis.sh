#!/usr/bin/env bash
set -euo pipefail

# SmartDine Peak-Hour Crisis Simulator
# Runs all capstone commands in sequence to demonstrate the full AIOps stack
#
# IMPORTANT: This script only works AFTER you have implemented all 7 TODO
# functions and made both config changes. If any TODO function returns None,
# the corresponding endpoint will return a 501 error.
#
# Complete all 9 edits in docs/instructions.md first, then run this script
# to see the full crisis flow end-to-end.

echo "=============================================="
echo "  SmartDine Peak-Hour Crisis Simulator"
echo "  Capstone: End-to-End AIOps Platform"
echo ""
echo "  NOTE: All 7 TODO functions must be"
echo "  implemented before running this script."
echo "=============================================="
echo ""

BASE_URL="http://localhost:7000"

echo ">>> Phase 0 — Verify Services"
curl -s "$BASE_URL/health" | python3 -m json.tool
echo ""
sleep 2

echo ">>> Phase 1 — OBSERVE: View Crisis Status"
curl -s "$BASE_URL/crisis/status" | python3 -m json.tool
echo ""
sleep 2

echo ">>> Phase 1 — OBSERVE: Ingest Telemetry"
curl -s -X POST "$BASE_URL/telemetry/ingest" \
  -H "Content-Type: application/json" \
  -d '{}' | python3 -m json.tool
echo ""
sleep 2

echo ">>> Phase 1 — DETECT: Run Anomaly Detection"
curl -s -X POST "$BASE_URL/anomaly/detect" \
  -H "Content-Type: application/json" \
  -d '{}' | python3 -m json.tool
echo ""
sleep 2

echo ">>> Phase 1 — DETECT: Time-Series Prediction"
curl -s -X POST "$BASE_URL/anomaly/predict" \
  -H "Content-Type: application/json" \
  -d '{}' | python3 -m json.tool
echo ""
sleep 2

echo ">>> Phase 2 — EXPLAIN: LLM Incident Explanation"
curl -s -X POST "$BASE_URL/incident/explain" \
  -H "Content-Type: application/json" \
  -d '{}' | python3 -m json.tool
echo ""
sleep 2

echo ">>> Phase 2 — EXPLAIN: RAG Knowledge Query"
curl -s -X POST "$BASE_URL/incident/rag-query" \
  -H "Content-Type: application/json" \
  -d '{"query": "connection pool exhaustion during peak traffic"}' \
  | python3 -m json.tool
echo ""
sleep 2

echo ">>> Phase 2 — EXPLAIN: Incident Classification"
curl -s -X POST "$BASE_URL/incident/classify" \
  -H "Content-Type: application/json" \
  -d '{}' | python3 -m json.tool
echo ""
sleep 2

echo ">>> Phase 3 — AUTOMATE: Platform Rollback"
curl -s -X POST "$BASE_URL/platform/rollback" \
  -H "Content-Type: application/json" \
  -d '{}' | python3 -m json.tool
echo ""
sleep 2

echo ">>> Phase 3 — AUTOMATE: Policy Check"
curl -s -X POST "$BASE_URL/platform/policy-check" \
  -H "Content-Type: application/json" \
  -d '{"action": "rollback"}' | python3 -m json.tool
echo ""
sleep 2

echo ">>> Phase 4 — HEAL: Autonomous Resolution"
curl -s -X POST "$BASE_URL/healing/auto-resolve" \
  -H "Content-Type: application/json" \
  -d '{}' | python3 -m json.tool
echo ""
sleep 2

echo ">>> Phase 4 — HARDEN: Chaos Test"
curl -s -X POST "$BASE_URL/chaos/test" \
  -H "Content-Type: application/json" \
  -d '{"type": "connection_pool_exhaustion"}' \
  | python3 -m json.tool
echo ""
sleep 2

echo ">>> Phase 4 — OPTIMIZE: Cost Analysis"
curl -s -X POST "$BASE_URL/cost/optimize" \
  -H "Content-Type: application/json" \
  -d '{}' | python3 -m json.tool
echo ""
sleep 2

echo ">>> Phase 5 — GOVERN: Security Scan"
curl -s -X POST "$BASE_URL/security/scan" \
  -H "Content-Type: application/json" \
  -d '{"type": "post_incident"}' | python3 -m json.tool
echo ""
sleep 2

echo ">>> Phase 5 — GOVERN: Compliance Check"
curl -s -X POST "$BASE_URL/compliance/check" \
  -H "Content-Type: application/json" \
  -d '{}' | python3 -m json.tool
echo ""
sleep 2

echo ">>> Phase 5 — GOVERN: Audit Trail"
curl -s "$BASE_URL/audit/trail" | python3 -m json.tool
echo ""
sleep 2

echo ">>> Phase 5 — MEASURE: ROI Calculation"
curl -s -X POST "$BASE_URL/roi/calculate" \
  -H "Content-Type: application/json" \
  -d '{}' | python3 -m json.tool
echo ""
sleep 2

echo ">>> RESOLUTION: Crisis Resolved"
curl -s -X POST "$BASE_URL/crisis/resolve" \
  -H "Content-Type: application/json" \
  -d '{}' | python3 -m json.tool
echo ""
sleep 2

echo ">>> EXECUTIVE SUMMARY"
curl -s "$BASE_URL/roi/executive-summary" | python3 -m json.tool
echo ""

echo "=============================================="
echo "  Crisis Resolved! SmartDine is stable."
echo "  Open Grafana at http://localhost:3000"
echo "=============================================="

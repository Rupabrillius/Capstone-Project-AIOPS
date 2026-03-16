# SmartDine Crisis Simulator

Automated script that runs the full capstone crisis sequence.

## Usage

```bash
chmod +x simulate_crisis.sh
./simulate_crisis.sh
```

This executes all API calls in order, demonstrating the full AIOps crisis resolution flow from detection through remediation to ROI measurement.

## What It Does

1. Verifies gateway health
2. Views crisis status (telemetry contracts, SLOs)
3. Ingests telemetry and correlates 312 alerts into 3 incidents
4. Runs ML anomaly detection and time-series prediction
5. Gets LLM-powered incident explanation
6. Queries RAG knowledge base for similar past incidents
7. Classifies incident severity and blast radius
8. Executes GitOps rollback with policy-as-code validation
9. Runs autonomous healing with confidence-based decision
10. Validates fix with chaos engineering
11. Analyzes cost impact and optimization opportunities
12. Runs security scan and compliance check
13. Reviews immutable audit trail
14. Calculates ROI and generates executive summary
15. Confirms full crisis resolution

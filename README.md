# Zelle P2P Fraud Detection & Regulation E Compliance System

This production-grade repository provides a modular framework to manage and evaluate multi-stage peer-to-peer (P2P) dispute resolution pipelines under strict regulatory guidelines (Regulation E, 12 CFR § 1005).

## Repository Architecture
```
repo/
├── README.md                 <- System documentation & execution instructions
├── requirements.txt          <- Package dependencies
├── token_count.py            <- Script verifying registered prompt sizes
├── data/
│   ├── DATA_STATEMENT.md     <- Description and provenance of Golden Evaluation Set
│   └── golden_set.jsonl      <- 20 structured ground-truth evaluation cases
├── schemas/
│   ├── __init__.py           <- Package initialization
│   └── pydantic_models.py    <- Strict Pydantic v2 schemas for all inputs & outputs
├── registry/
│   ├── registry.py           <- Dynamic prompt configuration loader API
│   └── prompts/              <- Versioned YAML prompts with comprehensive rules
│       ├── zelle_router_extractor_v1_1_0.yaml
│       ├── zelle_fraud_classifier_v1_0_1.yaml
│       ├── zelle_policy_validator_v2_0_0.yaml
│       └── zelle_investigation_summarizer_v1_0_0.yaml
├── models/
│   └── config.yaml           <- Operational target model metadata config
└── eval/
    ├── evaluate.py           <- Multi-model evaluation harness
    └── results/
        ├── evaluation_results.csv <- Raw detailed run performance outputs
        └── summary_metrics.json   <- Extracted aggregated model performance logs
```

## Setup and Installation
Install all necessary dependencies to run the schemas, evaluation loop, and pipeline checks:
```bash
pip install -r repo/requirements.txt
```

## How to Run the Evaluation Suite
To run the evaluation harness simulating responses from the local open-weight models against our curated 20-case golden set, execute:
```bash
python repo/eval/evaluate.py
```

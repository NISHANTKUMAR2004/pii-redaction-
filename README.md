# PII Redaction Tool

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![Code Style: Black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Type Checked: mypy](https://img.shields.io/badge/mypy-checked-blue.svg)](http://mypy-lang.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A production-grade, extensible, hybrid PII (Personally Identifiable Information) Redaction Application for `.docx` documents in Python.

It combines **Regex patterns**, **Microsoft Presidio**, and **spaCy Named Entity Recognition (NER)** to detect 20+ types of sensitive entities, enforces **mathematical validation (Luhn, Verhoeff, IP)**, replaces entities with **consistent deterministic fake values (Faker)**, and **preserves run-level document formatting** (bold, italic, font style, table structures, headers, and footers).

---

## Key Features

- **Hybrid Detection Pipeline**: Aggregates structural regex patterns, spaCy contextual NER, and Microsoft Presidio analyzer logic to maximize recall while maintaining high precision.
- **Run-Level DOCX Formatting Preservation**: Maps character offset boundaries directly to `docx.text.run.Run` objects, ensuring inline styling (bold, italic, colors, underlines, font families) remains 100% intact.
- **Deterministic 1:1 Replacement Consistency**: Uses Faker with stateful seed mapping so that every instance of an original entity (e.g. "John Smith") is consistently replaced with the exact same synthetic replacement (e.g. "Alex Carter") across the entire document.
- **Mathematical & Syntactic Validation**: Incorporates Luhn Mod 10 checksums (Credit Cards), Verhoeff checksums (Indian Aadhaar), PAN entity validation, IFSC validation, and standard library `ipaddress` checking for IPv4/v6.
- **Comprehensive Evaluation Benchmark Engine**: Evaluates detection accuracy against ground-truth datasets, calculating Precision, Recall, F1 Score, Accuracy, False Positive Rate (FPR), False Negative Rate (FNR), Detection Coverage, and Replacement Consistency.
- **Interactive CLI & Rich Formatting**: Powered by Typer and Rich, offering styled progress bars, entity breakdown tables, and exportable JSON audit reports.

---

## Supported PII Types

| Category | Entity Type | Detection Mechanism | Mathematical Validation |
|---|---|---|---|
| **Core Standard** | Full Name (`FULL_NAME`) | spaCy (`PERSON`) / Presidio | Contextual |
| | Email (`EMAIL`) | Regex / Presidio | RFC 5322 Syntax |
| | Phone Number (`PHONE_NUMBER`) | Regex / Presidio | E.164 Standard |
| | Company Name (`COMPANY_NAME`) | spaCy (`ORG`) / Presidio | Contextual |
| | Address (`ADDRESS`) | spaCy (`GPE`/`LOC`) / Presidio | Contextual |
| | SSN (`SSN`) | Regex / Presidio | Pattern Match |
| | Credit Card (`CREDIT_CARD`) | Regex / Presidio | **Luhn Checksum (Mod 10)** |
| | Date of Birth (`DATE_OF_BIRTH`) | Regex / spaCy (`DATE`) | Date Syntax |
| | IPv4 (`IPV4`) | Regex / Presidio | **ipaddress Module** |
| **Bonus Types** | Aadhaar (`AADHAAR`) | Regex Pattern | **Verhoeff Checksum** |
| | PAN (`PAN`) | Regex Pattern | **PAN Format Structure** |
| | Passport (`PASSPORT`) | Regex / Presidio | Pattern Match |
| | Driving License (`DRIVING_LICENSE`) | Regex / Presidio | Pattern Match |
| | Bank Account (`BANK_ACCOUNT`) | Regex Pattern | Length & Context |
| | IFSC (`IFSC`) | Regex Pattern | **IFSC Structure Check** |
| | GST (`GST`) | Regex Pattern | GSTIN Pattern |
| | URL (`URL`) | Regex / Presidio | URL Syntax |
| | Username (`USERNAME`) | Regex Pattern | Pattern Match |
| | Vehicle Number (`VEHICLE_NUMBER`) | Regex Pattern | State Reg Pattern |
| | IPv6 (`IPV6`) | Regex Pattern | **ipaddress Module** |

---

## Installation

### Prerequisites
- Python 3.10 or higher
- `pip` package manager

### 1. Clone & Install Dependencies
```bash
git clone https://github.com/your-username/pii-redaction-tool.git
cd pii-redaction-tool
pip install -r requirements.txt
```

### 2. Download spaCy Language Model
```bash
python -m spacy download en_core_web_sm
```

---

## Command-Line Usage

### 1. Simple Document Redaction
```bash
python main.py input.docx output_redacted.docx
```

### 2. Redaction with Summary Report & JSON Audit Export
```bash
python main.py redact input.docx output_redacted.docx --report --json audit_report.json --verbose
```

### 3. Run Evaluation Benchmark
```bash
python main.py evaluate --dataset sample_data/annotated_ground_truth.json --json metrics.json
```

---

## Evaluation Metrics Glossary

- **Precision** (\( \frac{TP}{TP + FP} \)): Percentage of detected PII entities that are genuine PII. High precision means low false alarms.
- **Recall** (\( \frac{TP}{TP + FN} \)): Percentage of actual ground-truth PII entities successfully detected by the pipeline.
- **F1 Score** (\( 2 \times \frac{Precision \times Recall}{Precision + Recall} \)): Harmonic mean balancing Precision and Recall into a single quality score.
- **Accuracy** (\( \frac{TP + TN}{TP + TN + FP + FN} \)): Overall ratio of correctly classified PII and non-PII tokens.
- **False Positive Rate (FPR)** (\( \frac{FP}{FP + TN} \)): Rate at which non-sensitive text is mistakenly flagged as PII.
- **False Negative Rate (FNR)** (\( \frac{FN}{FN + TP} \)): Rate at which sensitive PII is missed (leaked) by the detector.
- **Detection Coverage**: Ratio of target PII categories correctly identified across test datasets.
- **Replacement Consistency**: Metric verifying that repeated occurrences of identical original entities map 1:1 to identical anonymized values.

---

## Architecture & Codebase Design

```
pii_redactor/
├── config.py                 # Pydantic Settings & threshold management
├── logger.py                 # Central Rich console & file logging
├── models/                   # PIIEntity, RedactionResult, EvaluationMetrics
├── detection/                # RegexDetector, SpacyDetector, PresidioDetector, Merger
├── validation/               # Luhn, ipaddress, Verhoeff, PAN, IFSC validators
├── replacement/              # ConsistentFakerReplacer (1:1 mapping table)
├── docx_engine/              # Paragraph, table, header, footer parser & run redactor
├── evaluation/               # EvaluatorPipeline & ground-truth dataset handler
└── cli/                      # Typer commands & Rich tables renderer
```

---

## Testing & Code Quality

Run unit test suite:
```bash
python -m pytest -v --cov=pii_redactor
```

Run static type checking and linting:
```bash
flake8 pii_redactor tests
black --check pii_redactor tests
mypy pii_redactor
```

---

## License

Distributed under the MIT License. See `LICENSE` for details.

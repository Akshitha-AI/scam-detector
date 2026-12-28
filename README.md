# ClearSignal

ClearSignal is a polished, privacy-friendly scam message analyzer. It runs locally,
scores suspicious patterns, and explains why a message needs caution.

## Features

- Weighted scam-risk analysis for urgency, threats, secret requests, prizes,
  payment requests, suspicious links, and job scams
- Normalization for mixed case, extra spacing, and common character substitutions
- A responsive, accessible interface with quick examples and camera/OCR support
- JSON API with input validation and local-only analysis
- No message storage, accounts, API keys, or external backend required

## Run

```powershell
python -m backend.app
```

Open `http://127.0.0.1:8000`.

## Test

```powershell
python -m unittest discover -s tests -v
```

## Safety

This is a rule-based educational tool, not a definitive fraud detector. It can
miss real scams and flag benign messages. Verify sensitive requests through an
official website or a previously known contact method.


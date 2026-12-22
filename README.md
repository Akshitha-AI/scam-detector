# scam-detector
Checks suspicious messages for scam warning signs and explains the risk.

## Results

Evaluated with `backend.evaluate`, which flags messages with a score of 30 or
higher:

| Dataset | Messages | True positives | False positives | False negatives | True negatives | Precision | Recall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Dev | 64 | 32 | 0 | 0 | 32 | 1.0000 | 1.0000 |
| Test | 40 | 19 | 1 | 1 | 19 | 0.9500 | 0.9500 |

These are results from the included placeholder messages, not a guarantee of
real-world accuracy.

## Limitations

The datasets are small and partly invented. The detector can still miss scams
and flag genuine messages. Add your own real, anonymized messages to improve
the evaluation and tune rules using the dev set only; keep the test set for
final checks.

## Run the evaluations and tests

From the repository root, run:

```text
python -m backend.evaluate data/dev_messages.csv
python -m backend.evaluate data/test_messages.csv
python -m unittest discover -s tests -t .
```

## Open the website

From the repository root, start the local web app:

```text
python -m backend.api
```

Then open `http://127.0.0.1:8000` in your browser. The site has Home, Message
Checker, How it works, Safety tips, and About pages. Use the navigation and
page buttons to move between them. The checker sends messages to the local
detector. Stop the server with Ctrl+C.

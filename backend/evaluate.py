import csv
import sys
from pathlib import Path

from backend.link_checker import analyse


def evaluate(csv_path):
    counts = {"tp": 0, "fp": 0, "fn": 0, "tn": 0}
    mistakes = []

    with Path(csv_path).open(encoding="utf-8-sig", newline="") as file:
        for row_number, row in enumerate(csv.DictReader(file), start=2):
            message = row["message"]
            label = row["label"].strip().lower()
            if label not in {"scam", "genuine"}:
                raise ValueError(f"Invalid label on CSV row {row_number}: {label!r}")

            result = analyse(message)
            predicted = "scam" if result["score"] >= 30 else "genuine"
            actual_scam = label == "scam"
            predicted_scam = predicted == "scam"

            if actual_scam and predicted_scam:
                counts["tp"] += 1
            elif not actual_scam and predicted_scam:
                counts["fp"] += 1
            elif actual_scam:
                counts["fn"] += 1
            else:
                counts["tn"] += 1

            if actual_scam != predicted_scam:
                mistakes.append((row_number, message, label, predicted, result))

    precision_denominator = counts["tp"] + counts["fp"]
    recall_denominator = counts["tp"] + counts["fn"]
    precision = counts["tp"] / precision_denominator if precision_denominator else 0
    recall = counts["tp"] / recall_denominator if recall_denominator else 0

    print(f"True positives: {counts['tp']}")
    print(f"False positives: {counts['fp']}")
    print(f"False negatives: {counts['fn']}")
    print(f"True negatives: {counts['tn']}")
    print(f"Precision: {precision:.4f}")
    print(f"Recall: {recall:.4f}")

    print("Wrongly classified messages:")
    if not mistakes:
        print("None")
    for row_number, message, actual, predicted, result in mistakes:
        reasons = "; ".join(result["reasons"]) or "none"
        print(
            f"Row {row_number}: actual={actual}, predicted={predicted}, "
            f"score={result['score']}, reasons={reasons}, message={message}"
        )


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python -m backend.evaluate <messages.csv>")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    evaluate(sys.argv[1])


if __name__ == "__main__":
    main()

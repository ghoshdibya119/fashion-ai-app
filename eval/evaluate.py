import csv
from pathlib import Path
import sys
from collections import defaultdict

# Fix import path
sys.path.append(str(Path(__file__).resolve().parents[1]))

from app.ai_mock import classify_image

FIELDS = ["garment_type", "style", "material", "occasion"]


def safe_read_csv(path: Path):
    if not path.exists():
        raise FileNotFoundError(f"CSV file not found: {path}")

    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def evaluate(rows):
    scores = defaultdict(int)
    total = len(rows)

    for row in rows:
        try:
            pred = classify_image(row["filename"])

            for field in FIELDS:
                if getattr(pred, field, None) == row.get(field):
                    scores[field] += 1

        except Exception as e:
            print(f"Error processing row {row}: {e}")

    return scores, total


def print_results(scores, total):
    print("\n========== Evaluation Summary ==========\n")

    for field in FIELDS:
        correct = scores[field]
        accuracy = (correct / total) if total > 0 else 0
        print(f"{field:15}: {correct}/{total} = {accuracy:.2%}")

    overall = sum(scores.values()) / (total * len(FIELDS)) if total > 0 else 0

    print("\n----------------------------------------")
    print(f"Overall Accuracy : {overall:.2%}")
    print("----------------------------------------\n")

    print("Note:")
    print("- This evaluation uses filename-based mock classifier.")
    print("- Accuracy depends on keyword presence in filenames.")
    print("- Not a true vision-based evaluation.\n")


def main():
    csv_path = Path(__file__).resolve().parent / "labeled_test_set.csv"

    rows = safe_read_csv(csv_path)
    scores, total = evaluate(rows)
    print_results(scores, total)


if __name__ == "__main__":
    main()
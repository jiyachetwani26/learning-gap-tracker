"""Learning Gap Tracker. Needs only Python 3.

Usage:
  python gap_tracker.py questions.csv quiz1.csv              (one quiz)
  python gap_tracker.py questions.csv quiz1.csv quiz2.csv    (compare two)
quiz2 must use the same question ids and topic tags as quiz1's questions file.
"""
import csv
import sys

THRESHOLD = 50  # a topic score below this percentage needs support


def read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return [{k.strip(): (v or "").strip() for k, v in row.items()}
                for row in csv.DictReader(f)]


def score(questions, responses):
    """Return {roll_code: {topic: percentage}}."""
    topics = {}
    for q in questions:
        topics.setdefault(q["topic"], []).append(q)
    results = {}
    for row in responses:
        code = row["roll_code"]
        missing = [q["question"] for q in questions if q["question"] not in row]
        if missing:
            sys.exit(f"Missing question columns: {', '.join(missing)}")
        if code in results:
            sys.exit(f"Duplicate roll code: {code}")
        results[code] = {
            topic: 100 * sum(row[q["question"]].upper() == q["answer"].upper()
                             for q in qs) / len(qs)
            for topic, qs in topics.items()
        }
    if not results:
        sys.exit("No student responses found.")
    return results


def averages(results):
    topics = next(iter(results.values())).keys()
    return {t: sum(r[t] for r in results.values()) / len(results) for t in topics}


def main(args):
    if len(args) not in (2, 3):
        sys.exit(__doc__)
    questions = read_csv(args[0])
    first = score(questions, read_csv(args[1]))

    print("\nCLASS SUMMARY (weakest topic first)")
    for topic, avg in sorted(averages(first).items(), key=lambda x: x[1]):
        weak = sum(r[topic] < THRESHOLD for r in first.values())
        print(f"  {topic:<15} average {avg:5.1f}%   {weak} of {len(first)} need support")

    print("\nSTUDENTS NEEDING SUPPORT")
    for code, result in first.items():
        gaps = [f"{t} ({p:.0f}%)" for t, p in result.items() if p < THRESHOLD]
        print(f"  {code}: {', '.join(gaps) if gaps else 'no topic below threshold'}")

    with open("student_report.csv", "w", newline="", encoding="utf-8") as f:
        out = csv.writer(f)
        topics = list(next(iter(first.values())))
        out.writerow(["roll_code", *topics, "needs_support_in"])
        for code, r in first.items():
            out.writerow([code, *(round(r[t], 1) for t in topics),
                          "; ".join(t for t in topics if r[t] < THRESHOLD)])
    print("\nSaved student_report.csv")

    if len(args) == 3:
        second = score(questions, read_csv(args[2]))
        common = first.keys() & second.keys()
        if not common:
            sys.exit("No students took both quizzes.")
        before = averages({c: first[c] for c in common})
        after = averages({c: second[c] for c in common})
        print(f"\nCHANGE FOR {len(common)} STUDENTS WHO TOOK BOTH QUIZZES")
        for t in before:
            print(f"  {t:<15} {before[t]:5.1f}% -> {after[t]:5.1f}%  ({after[t] - before[t]:+.1f})")


if __name__ == "__main__":
    main(sys.argv[1:])

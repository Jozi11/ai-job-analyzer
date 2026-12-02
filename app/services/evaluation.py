def skill_counts(predicted, expected):
    tp = len(set(predicted) & set(expected))
    fp = len(set(predicted) - set(expected))
    fn = len(set(expected) - set(predicted))
    return {"tp": tp, "fp": fp, "fn": fn}


def aggregate_scores(all_counts):
    total_tp = sum(counts["tp"] for counts in all_counts)
    total_fp = sum(counts["fp"] for counts in all_counts)
    total_fn = sum(counts["fn"] for counts in all_counts)

    precision = total_tp / (total_tp + total_fp) if (total_tp + total_fp) > 0 else 0
    recall = total_tp / (total_tp + total_fn) if (total_tp + total_fn) > 0 else 0
    f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0

    return {"precision": precision, "recall": recall, "f1": f1}
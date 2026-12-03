import json, os
from scorer import compare, load_json

d = os.path.dirname(os.path.abspath(__file__))
ranked = compare(load_json(os.path.join(d, "sample_ideas.json")))
stats = {
    "count": len(ranked),
    "top_idea": ranked[0][0],
    "top_score": ranked[0][1],
    "mean_score": round(sum(s for _, s in ranked) / len(ranked), 2),
}
with open(os.path.join(d, "summary_stats.json"), "w") as f:
    json.dump(stats, f, indent=2)
    f.write("\n")
print(stats)

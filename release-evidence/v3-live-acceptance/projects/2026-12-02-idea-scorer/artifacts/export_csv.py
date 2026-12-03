import csv, json, os

d = os.path.dirname(os.path.abspath(__file__))
ideas = json.load(open(os.path.join(d, "sample_ideas.json")))
for i in ideas:
    i["score"] = round(0.5 * i["impact"] + 0.3 * i["feasibility"] + 0.2 * i["novelty"], 2)
ideas.sort(key=lambda i: i["score"], reverse=True)

with open(os.path.join(d, "ranked_export.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["rank", "name", "impact", "feasibility", "novelty", "score"])
    for r, i in enumerate(ideas, 1):
        w.writerow([r, i["name"], i["impact"], i["feasibility"], i["novelty"], i["score"]])
print(f"wrote {len(ideas)} rows")

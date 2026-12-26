import os

import i10

if not os.environ["I10_API_KEY"]:
    raise EnvironmentError("I10_API_KEY is missing")

metrics: i10.Emails.MetricsResponse = i10.Emails.metrics()
print(f"Metrics for {metrics['start_date']} to {metrics['end_date']}")
for metric, value in metrics["totals"].items():
    print(f"{metric}: {value}")

print("\n--- Broken down by period and domain ---")
params: i10.Emails.MetricsParams = {
    "dimensions": ["period", "domain"],
    "metrics": ["sent", "delivered", "opened"],
    "granularity": "daily",
}
breakdown: i10.Emails.MetricsResponse = i10.Emails.metrics(params=params)
for row in breakdown.get("data", []):
    print(row)

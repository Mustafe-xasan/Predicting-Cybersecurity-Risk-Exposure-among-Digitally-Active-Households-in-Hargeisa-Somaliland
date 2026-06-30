import json
with open('models/metrics.json') as f:
    print(json.dumps(json.load(f), indent=2))

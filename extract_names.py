import json

# Extract all person names from dev data
with open('data/dev.jsonl', 'r') as f:
    for line in f:
        item = json.loads(line)
        for ent in item.get('entities', []):
            if ent['label'] == 'PERSON_NAME':
                name = item['text'][ent['start']:ent['end']]
                print(f"Name: '{name}'")

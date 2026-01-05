import json
import os

data = []
try:
    if os.path.exists('captured_traffic.jsonl'):
        with open('captured_traffic.jsonl', 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    data.append(json.loads(line))
                except:
                    pass
    elif os.path.exists('captured_traffic.json'):
        with open('captured_traffic.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
    else:
        print("No traffic file found.")
        exit()
        
    print(f"Total entries: {len(data)}")
    for entry in data:
        if entry.get('method') == 'POST':
            url = entry.get('url', '')
            # Filter for interesting actions
            if 'action=CreateItem' in url or 'action=SendItem' in url or 'action=' in url:
                 print(f"--- POTENTIAL MATCH ---\nURL: {url}")
                 print(f"Headers: {entry.get('headers')}")
                 print(f"Post Data: {entry.get('post_data')}")
                 print("-----------------------")

except Exception as e:
    print(f"Error: {e}")

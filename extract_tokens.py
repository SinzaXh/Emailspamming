import json
import urllib.parse
import os

def get_latest_auth_info():
    data = []
    try:
        # Try reading JSONL first
        if os.path.exists('captured_traffic.jsonl'):
            with open('captured_traffic.jsonl', 'r', encoding='utf-8') as f:
                for line in f:
                    try:
                        data.append(json.loads(line))
                    except:
                        pass
        # Fallback to JSON if JSONL doesn't exist
        elif os.path.exists('captured_traffic.json'):
            with open('captured_traffic.json', 'r', encoding='utf-8') as f:
                data = json.load(f)
        else:
            print("No captured traffic file found.")
            return None
            
        # Find the last request to service.svc to get the freshest tokens
        latest_entry = None
        for entry in reversed(data):
            if 'service.svc' in entry.get('url', '') and entry.get('type') == 'request':
                latest_entry = entry
                break
        
        if not latest_entry:
            print("No service.svc request found in log.")
            return None

        headers = latest_entry['headers']
        auth_info = {
            'url_base': latest_entry['url'].split('?')[0], # e.g. https://outlook.live.com/owa/0/service.svc
            'authorization': headers.get('authorization'),
            'x-owa-sessionid': headers.get('x-owa-sessionid'),
            'x-anchormailbox': headers.get('x-anchormailbox'),
            'x-tenantid': headers.get('x-tenantid'),
            'cookie': headers.get('cookie'), # Might be needed if not in session
            'user-agent': headers.get('user-agent')
        }
        return auth_info

    except Exception as e:
        print(f"Error reading log: {e}")
        return None

if __name__ == "__main__":
    info = get_latest_auth_info()
    if info:
        print("Found Auth Info:")
        print(json.dumps(info, indent=2))

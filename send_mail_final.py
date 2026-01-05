import requests
import json
import uuid
import urllib.parse
from extract_tokens import get_latest_auth_info

def send_mail():
    # 1. Get Auth Info from captured traffic
    auth_info = get_latest_auth_info()
    if not auth_info:
        print("Could not find auth info in captured_traffic.json. Please run test_playwright.py first.")
        return

    print("Loaded Auth Info from captured traffic.")

    # 2. Setup Session
    s = requests.Session()
    
    # 3. Construct Payload
    email = "crusherhacker@outook.com" # Updated to user's target
    
    # Structure based on standard OWA CreateItem requests
    payload_dict = {
        "__type": "CreateItemRequest:#Exchange",
        "Header": {
            "__type": "JsonRequestHeaders:#Exchange",
            "RequestServerVersion": "V2018_01_08",
            "TimeZoneContext": {
                "__type": "TimeZoneContext:#Exchange",
                "TimeZoneDefinition": {
                    "__type": "TimeZoneDefinitionType:#Exchange",
                    "Id": "Pacific Standard Time"
                }
            }
        },
        "Items": [
            {
                "__type": "Message:#Exchange",
                "Subject": "hy subject",
                "Body": {
                    "__type": "BodyContentType:#Exchange",
                    "BodyType": "HTML",
                    "Value": "hy body"
                },
                "ToRecipients": [
                    {
                        "Name": "Recipient",
                        "EmailAddress": {
                            "Address": email,
                            "Name": "Recipient"
                        }
                    }
                ]
            }
        ],
        "MessageDisposition": "SendAndSaveCopy"
    }

    # Serialize and Encode for Header
    json_payload = json.dumps(payload_dict)
    encoded_payload = urllib.parse.quote(json_payload)

    # 4. Construct Headers
    headers = {
        "User-Agent": auth_info.get('user-agent', "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"),
        "Content-Type": "application/json; charset=utf-8",
        "X-OWA-SessionId": auth_info.get('x-owa-sessionid', str(uuid.uuid4())),
        "X-Req-Source": "Mail",
        "Action": "CreateItem",
        "Authorization": auth_info.get('authorization'),
        "Cookie": auth_info.get('cookie'),
        "x-owa-urlpostdata": encoded_payload # The payload goes here!
    }

    if auth_info.get('x-anchormailbox'):
        headers['X-AnchorMailbox'] = auth_info.get('x-anchormailbox')
    
    if auth_info.get('x-tenantid'):
        headers['X-TenantId'] = auth_info.get('x-tenantid')

    # 5. Send Request
    base_url = auth_info['url_base']
    # Ensure we hit the service.svc endpoint
    if "service.svc" not in base_url:
        # Fallback if url_base is just the domain
        url = "https://outlook.live.com/owa/0/service.svc?action=CreateItem&app=Mail"
    else:
        # Replace action if present, or append
        if "action=" in base_url:
            # This is a bit hacky, better to reconstruct
            url = base_url.split("?")[0] + "?action=CreateItem&app=Mail"
        else:
            url = base_url + "?action=CreateItem&app=Mail"
    
    print(f"Sending email to {email} via {url}...")
    
    # Send with empty body, as payload is in header
    response = s.post(url, headers=headers, data=None)
    
    print(f"Response Code: {response.status_code}")
    print(f"Response Body: {response.text[:1000]}")
    
    if response.status_code == 200:
        print("Email sent successfully!")
    else:
        print("Failed to send email.")

if __name__ == "__main__":
    send_mail()
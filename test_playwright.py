from playwright.sync_api import sync_playwright
from api import Api
import time
import json

def run():
    # 1. Login using API
    api = Api()
    email = "devilhacker1966@outlook.com"
    password = "Devil#98789"
    print(f"Logging in as {email}...")
    
    # Note: We are using the modified api.py which returns ['success', cookies] on KMSI success
    result = api.loginMICROSOFT(email, password, None)
    
    if result[0] != "success":
        print("Login failed or unexpected response:", result[0])
        if result[0] == "raw":
            print("Raw response length:", len(result[1]))
        return

    cookies_dict = result[1]
    print("Login successful. Cookies captured.")

    # 2. Launch Playwright
    with sync_playwright() as p:
        print("Launching browser...")
        browser = p.chromium.launch(headless=False) 
        
        # Create context (HAR is optional, we rely on our custom logger now)
        context = browser.new_context()
        
        # 3. Prepare cookies
        playwright_cookies = []
        for name, value in cookies_dict.items():
            cookie = {
                "name": name,
                "value": value,
                "secure": True
            }
            if name.startswith("__Host-"):
                cookie["url"] = "https://login.live.com"
            else:
                cookie["domain"] = ".live.com"
                cookie["path"] = "/"
            playwright_cookies.append(cookie)

        context.add_cookies(playwright_cookies)
        print("Cookies added successfully.")
        
        # 5. Navigate
        page = context.new_page()
        
        # --- Custom Network Capture Setup ---
        # We use JSONL (JSON Lines) to be robust against crashes
        log_file = "captured_traffic.jsonl"
        # Clear old file
        with open(log_file, "w", encoding="utf-8") as f:
            pass

        def log_entry(entry):
            try:
                with open(log_file, "a", encoding="utf-8") as f:
                    f.write(json.dumps(entry) + "\n")
            except Exception as e:
                print(f"Error writing log: {e}")

        def handle_request(request):
            if request.resource_type in ["xhr", "fetch"]:
                print(f">> {request.method} {request.url}")
                try:
                    post_data = request.post_data
                except:
                    post_data = None
                
                entry = {
                    "type": "request",
                    "timestamp": time.time(),
                    "method": request.method,
                    "url": request.url,
                    "headers": request.headers,
                    "post_data": post_data
                }
                log_entry(entry)

        def handle_response(response):
            if response.request.resource_type in ["xhr", "fetch"]:
                try:
                    # Try to get text, might fail for binary
                    body = response.text()
                except Exception as exc:
                    body = f"[Body unavailable: {exc.__class__.__name__}]"

                entry = {
                    "type": "response",
                    "timestamp": time.time(),
                    "url": response.url,
                    "status": response.status,
                    "headers": response.headers,
                    "body": body
                }
                log_entry(entry)

        page.on("request", handle_request)
        page.on("response", handle_response)
        # ------------------------------------

        print("Navigating to Outlook...")
        page.goto("https://outlook.live.com/mail/0/")
        
        print("Waiting for page to load...")
        try:
            page.wait_for_selector("div#app", timeout=15000)
            print("Page loaded.")
        except:
            print("Timeout waiting for specific selector, but continuing.")

        print("\nBrowser is open. Please:")
        print("1. Click 'New Mail'.")
        print("2. Send an email to 'crusherhacker@outook.com'.")
        print("3. WAIT for the email to be sent.")
        print("4. Return here and press CTRL+C to stop.")
        print(f"Traffic is being saved to '{log_file}'.")
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\nStopping...")
        except Exception as e:
            print(f"\nBrowser closed or error: {e}")
        
        try:
            context.close()
        except Exception as exc:
            print(f"Context already closed: {exc}")

        try:
            browser.close()
        except Exception as exc:
            print(f"Browser already closed: {exc}")

if __name__ == "__main__":
    run()
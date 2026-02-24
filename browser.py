import requests
from playwright.sync_api import sync_playwright
import config

def get_websocket_debugger_url():
    """Gets the websocket debugger URL from the running Chrome instance."""
    try:
        response = requests.get(f"{config.CDP_URL}/json/version")
        response.raise_for_status()
        data = response.json()
        return data.get("webSocketDebuggerUrl")
    except requests.exceptions.RequestException as e:
        print(f"Error connecting to Chrome CDP: {e}")
        print(f"Make sure Chrome is running with --remote-debugging-port={config.CDP_PORT}")
        return None

def connect_to_browser(p):
    """Connects Playwright to the existing Chrome instance."""
    ws_url = get_websocket_debugger_url()
    if not ws_url:
        return None, None
    
    print(f"Connecting to browser via {ws_url}...")
    try:
        browser = p.chromium.connect_over_cdp(ws_url)
        # Assuming the first context is the one we want to use.
        context = browser.contexts[0]
        return browser, context
    except Exception as e:
        print(f"Failed to connect to browser over CDP: {e}")
        return None, None

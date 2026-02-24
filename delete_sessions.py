import json
import time
import os
from playwright.sync_api import sync_playwright
import config
from browser import connect_to_browser
from services import chatgpt, gemini, claude, grok

# Mapping of service names to their imported modules
SERVICE_MODULES = {
    "chatgpt": chatgpt,
    "gemini": gemini,
    "claude": claude,
    "grok": grok
}

def load_sessions_to_delete():
    """Reads the JSON file containing the sessions to delete."""
    if not os.path.exists(config.OUTPUT_FILE):
        print(f"Error: {config.OUTPUT_FILE} not found. Did you run the scraper first?")
        return {}
        
    try:
        with open(config.OUTPUT_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error reading JSON: {e}")
        return {}


def main():
    print("Starting deletion process...")
    sessions_to_delete = load_sessions_to_delete()
    
    if not sessions_to_delete:
         print("No sessions to delete found or file is empty.")
         return

    with sync_playwright() as p:
        browser, context = connect_to_browser(p)
        if not browser:
            print("Exiting due to connection failure.")
            return

        # Give a small delay
        time.sleep(2)
        
        # Determine the page to use.
        if context.pages:
             page = context.pages[0]
        else:
             page = context.new_page()

        for service_name, sessions in sessions_to_delete.items():
            if not sessions:
                print(f"Skipping {service_name}, no sessions listed for deletion.")
                continue

            url = config.SERVICES.get(service_name)
            print(f"\n--- Deleting from {service_name.upper()} ---")
            
            # Find an existing page for this service
            page = None
            service_domain = url.split('://')[1].split('/')[0]
            
            for p in context.pages:
                if service_domain in p.url:
                    page = p
                    print(f"Found existing tab for {service_name}: {p.url}")
                    break
            
            # If not found, create a new one
            if not page:
                print(f"Creating new tab for {service_name}...")
                page = context.new_page()

            # Bring page to front
            try:
                page.bring_to_front()
            except Exception:
                pass
            
            # Navigate to the service ONLY if it's a new tab or the domain doesn't match
            try:
                if service_domain not in page.url:
                    page.goto(url, wait_until="networkidle", timeout=60000)
                    time.sleep(3)
                else:
                    print(f"Already on {service_domain}, skipping navigation to preserve state.")
                    time.sleep(2)
            except Exception as e:
                print(f"Error navigating to {url}: {e}")
                continue

            module = SERVICE_MODULES.get(service_name)
            if module:
                 for session_name in sessions:
                     success = False
                     try:
                         success = module.delete(page, session_name)
                     except Exception as e:
                         print(f"Error during deletion for '{session_name}': {e}")
                     
                     if success:
                         print(f"Successfully deleted: {session_name}")
                     else:
                         print(f"Failed to delete: {session_name}")
                     
                     # Add a small delay between deletions to avoid hitting rate limits or triggering bot detection
                     time.sleep(1)
            else:
                print(f"No module found for {service_name}")

        print("\nDeletion process complete.")

if __name__ == "__main__":
    main()

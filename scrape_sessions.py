import json
import time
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

def main():
    print("Starting scraping process...")
    
    with sync_playwright() as p:
        browser, context = connect_to_browser(p)
        if not browser:
            print("Exiting due to connection failure.")
            return

        # Give a small delay for everything to settle
        time.sleep(2)
        
        scraped_data = {}

        for service_name, url in config.SERVICES.items():
            print(f"\n--- Processing {service_name.upper()} ---")
            
            # Find an existing page for this service
            page = None
            service_domain = url.split('://')[1].split('/')[0] # e.g. chatgpt.com
            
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
                    page.goto(url, wait_until="domcontentloaded", timeout=60000)
                    # Give it a moment for dynamically loaded elements (like React/Vue histories) to mount
                    time.sleep(5)
                else:
                    print(f"Already on {service_domain}, skipping navigation to preserve state.")
                    time.sleep(2) # Just a small delay in case we just switched tabs
            except Exception as e:
                print(f"Error navigating to {url}: {e}")
                continue

            # Let the specific module handle the scraping logic
            module = SERVICE_MODULES.get(service_name)
            if module:
                try:
                    sessions = module.scrape(page)
                    scraped_data[service_name] = sessions
                    print(f"Found {len(sessions)} sessions for {service_name}.")
                    
                    if not sessions:
                        print(f"Saving debug HTML for {service_name}...")
                        with open(f"debug_{service_name}.html", "w", encoding="utf-8") as f:
                            f.write(page.content())
                except Exception as e:
                    print(f"Error scraping {service_name}: {e}")
                    scraped_data[service_name] = []
            else:
                print(f"No module found for {service_name}")

        
        # Save to JSON
        print(f"\nSaving results to {config.OUTPUT_FILE}...")
        try:
             with open(config.OUTPUT_FILE, 'w', encoding='utf-8') as f:
                 json.dump(scraped_data, f, indent=4, ensure_ascii=False)
             print("Done!")
        except Exception as e:
             print(f"Error saving to JSON: {e}")

        # Keep browser connected until we explicitly finish
        print("\nScraping complete. You can now filter the JSON file.")

if __name__ == "__main__":
    main()

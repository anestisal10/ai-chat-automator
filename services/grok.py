import time
import urllib.parse

def scrape(page):
    """Scrapes chat session names from Grok."""
    print("Scraping Grok...")
    sessions = []
    
    try:
        # Wait for the conversation items in the sidebar
        page.wait_for_selector('div[cmdk-item][data-value^="conversation:"]', timeout=10000)
    except Exception:
        print("Could not find Grok chat history.")
        return []

    elements = page.query_selector_all('div[cmdk-item][data-value^="conversation:"] span.text-fg-primary')
    
    for el in elements:
        text = el.inner_text().strip()
        if text and text not in sessions:
            sessions.append(text)
            
    return sessions

def delete(page, session_name):
    """Deletes a specific chat session from Grok."""
    print(f"Attempting to delete Grok session: {session_name}")
    
    try:
        page.wait_for_selector('div[cmdk-item][data-value^="conversation:"]', timeout=10000)
    except Exception:
        print("Could not find Grok chat history.")
        return False

    # Find the specific chat item
    # Since text might have quotes, we handle quotes in session_name carefully
    safe_name = session_name.replace('"', '\\"')
    xpath = f'//div[@cmdk-item and starts-with(@data-value, "conversation:")]//span[contains(@class, "text-fg-primary") and text()="{safe_name}"]/ancestor::div[@cmdk-item]'
    
    try:
        el = None
        max_scrolls = 15
        for _ in range(max_scrolls):
            el = page.query_selector(xpath)
            if el:
                break
                
            links = page.query_selector_all('div[cmdk-item][data-value^="conversation:"]')
            if links:
                box = links[-1].bounding_box()
                if box:
                    page.mouse.move(box['x'] + box['width'] / 2, box['y'] + box['height'] / 2)
                    page.mouse.wheel(0, 800)
                    time.sleep(1)
                
        if not el:
            print(f"Session '{session_name}' not found after scrolling.")
            return False
            
        # Hover the element - if there is a delete button that appears on hover
        el.hover()
        time.sleep(1)
        
        # Check if right clicking or hovering brings up an options menu or a trash icon
        # Currently, the HTML snippet didn't reveal a visible options button in the sidebar.
        # Often, in Grok, you might have to right-click the sidebar item to delete it, or open the chat to delete.
        
        # Try finding a button inside the element (if one mounts on hover)
        del_btn = el.query_selector('button[aria-label*="Delete"], button[aria-label*="Remove"], svg.lucide-trash')
        if not del_btn:
            # Try right clicking it
            el.click(button="right")
            time.sleep(1)
            
            # Look for a context menu with "Delete"
            del_menu = page.query_selector('//div[contains(@role, "menuitem") and contains(., "Delete")]')
            if del_menu:
                del_menu.click()
            else:
                print("Could not find a delete button or right-click context menu item for Grok.")
                return False
        else:
            del_btn.click()
            
        time.sleep(0.5)
        
        # Confirm deletion
        confirm_btn = page.query_selector('//button[contains(., "Delete") or contains(., "Confirm")]')
        if confirm_btn:
            confirm_btn.click()
            time.sleep(1)
            return True
        else:
            print("Could not find confirmation button.")
            
    except Exception as e:
        print(f"Error during Grok deletion: {e}")
        
    return False

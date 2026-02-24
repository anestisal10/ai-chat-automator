import time

def scrape(page):
    """Scrapes chat session names from Claude."""
    print("Scraping Claude...")
    sessions = []
    
    try:
        # Wait for the chat history container or items to load
        page.wait_for_selector('a[data-dd-action-name="conversation-cell"]', timeout=10000)
    except Exception:
        print("Could not find Claude chat history.")
        return []

    elements = page.query_selector_all('a[data-dd-action-name="conversation-cell"] .truncate')
    
    for el in elements:
        text = el.inner_text().strip()
        if text and text not in sessions:
            sessions.append(text)
            
    return sessions

def delete(page, session_name):
    """Deletes a specific chat session from Claude."""
    print(f"Attempting to delete Claude session: {session_name}")
    
    try:
        page.wait_for_selector('a[data-dd-action-name="conversation-cell"]', timeout=10000)
    except Exception:
        print("Could not find Claude chat history.")
        return False

    # Find the specific chat row cell
    xpath = f"//div[contains(@class, 'group/cell') and .//div[contains(@class, 'truncate') and contains(text(), \"{session_name}\")]]"
    try:
        el = None
        max_scrolls = 15
        for _ in range(max_scrolls):
            el = page.query_selector(xpath)
            if el:
                break
                
            links = page.query_selector_all('a[data-dd-action-name="conversation-cell"]')
            if links:
                box = links[-1].bounding_box()
                if box:
                    page.mouse.move(box['x'] + box['width'] / 2, box['y'] + box['height'] / 2)
                    page.mouse.wheel(0, 800)
                    time.sleep(1)
                
        if not el:
            print(f"Session '{session_name}' not found after scrolling.")
            return False
            
        # Hover the row to reveal the options button
        el.hover()
        time.sleep(0.5)
        
        # Click the "Chat options" button inside that row
        options_btn = el.query_selector('button[aria-label="Chat options"]')
        if not options_btn:
            print("Could not find Chat options button.")
            return False
            
        options_btn.click()
        time.sleep(0.5)
        
        # Click "Delete" in the dropdown menu
        # Usually role="menuitem" with text "Delete" or "Διαγραφ"
        delete_menu_item = page.query_selector('//div[@role="menuitem" and (contains(., "Delete") or contains(., "Διαγραφ"))] | //button[contains(., "Delete") or contains(., "Διαγραφ")]')
        if delete_menu_item:
            delete_menu_item.click()
            time.sleep(0.5)
            
            # Confirm deletion - we look for the last button that matches "Delete" or "Διαγραφ" as the confirmation dialog pops up
            # We can find all buttons matching and click the last one, or specifically try to avoid the one in the menu
            confirm_btns = page.query_selector_all('//button[contains(., "Delete") or contains(., "Διαγραφ")]')
            
            if confirm_btns:
                # The confirmation button is usually the last one in the DOM in a modal
                confirm_btns[-1].click()
                time.sleep(1)
                return True
            else:
                print("Could not find the confirmation delete button.")
        else:
            print("Could not find 'Delete' in options menu.")
            
    except Exception as e:
        print(f"Error during Claude deletion sequence: {e}")
        
    return False

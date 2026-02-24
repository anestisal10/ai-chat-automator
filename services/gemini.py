import time

def scrape(page):
    """Scrapes chat session names from Gemini."""
    print("Scraping Gemini...")
    sessions = []
    
    try:
        page.wait_for_selector('a[href*="/app/"]', timeout=10000)
    except Exception:
        print("Could not find Gemini chat history.")
        return []

    elements = page.query_selector_all('a[href*="/app/"]')
    
    for el in elements:
        try:
             text = el.inner_text().strip()
             if text:
                 # Gemini appends 'Pinned conversation' (Καρφιτσωμένη συνομιλία) with a newline
                 clean_text = text.split('\n')[0].strip()
                 if clean_text and clean_text not in sessions:
                     sessions.append(clean_text)
        except Exception:
             pass
            
    return sessions

def delete(page, session_name):
    """Deletes a specific chat session from Gemini."""
    print(f"Attempting to delete Gemini session: {session_name}")
    
    try:
         page.wait_for_selector('a[href*="/app/"]', timeout=10000)
    except Exception:
         print("Could not find Gemini chat history.")
         return False

    # Find the link that contains the session name
    xpath = f"//a[contains(@href, '/app/') and contains(., '{session_name}')]"
    try:
         el = None
         max_scrolls = 15
         for _ in range(max_scrolls):
             el = page.query_selector(xpath)
             if el:
                 break
                 
             # scroll logic to trigger lazy load smoothly
             links = page.query_selector_all('a[href*="/app/"]')
             if links:
                 box = links[-1].bounding_box()
                 if box:
                     page.mouse.move(box['x'] + box['width'] / 2, box['y'] + box['height'] / 2)
                     page.mouse.wheel(0, 800)
                     time.sleep(1)
                 
         if not el:
              print(f"Session '{session_name}' not found after scrolling.")
              return False
              
         # Hover over the parent row to reveal the options button
         parent = el.evaluate_handle('node => node.parentElement')
         parent.hover()
         time.sleep(0.5)
         
         # The options button often has class conversation-actions-menu-button
         options_btn = parent.query_selector('.conversation-actions-menu-button, button[data-test-id="actions-menu-button"], button[aria-label*="πρόσφατα"], button[aria-label*="Recent"]')
         
         # If not found in parent, try grandparent
         if not options_btn:
              grandparent = parent.evaluate_handle('node => node.parentElement')
              grandparent.hover()
              time.sleep(0.5)
              options_btn = grandparent.query_selector('.conversation-actions-menu-button, button[data-test-id="actions-menu-button"]')
              
         if not options_btn:
              print("Could not find options button.")
              return False
              
         options_btn.click()
         time.sleep(0.5)
         
         # Match 'Delete' or Greek 'Διαγραφ'
         delete_menu_item = page.query_selector('//button[contains(@class, "mat-mdc-menu-item") and (contains(., "Delete") or contains(., "Διαγραφ"))] | //menu-item[contains(., "Delete") or contains(., "Διαγραφ")]')
         
         if delete_menu_item:
              delete_menu_item.click()
              time.sleep(0.5)
              
              confirm_btn = page.query_selector('//button[contains(., "Delete") or contains(., "Διαγραφ")]')
              if confirm_btn:
                   confirm_btn.click()
                   time.sleep(1)
                   return True
              else:
                   print("Could not find confirmation button.")
         else:
              print("Could not find 'Delete'/'Διαγραφή' in menu.")

    except Exception as e:
         print(f"Error during Gemini deletion: {e}")
         
    return False

import time

def scrape(page):
    """Scrapes chat session names from ChatGPT."""
    print("Scraping ChatGPT...")
    sessions = []
    
    try:
        page.wait_for_selector('nav[aria-label="Chat history"] a', timeout=10000)
    except Exception:
        print("Could not find chat history sidebar.")
        return []

    # Get the title text from div.truncate inside the a tag
    elements = page.query_selector_all('nav[aria-label="Chat history"] a div.truncate')
    
    for el in elements:
        text = el.inner_text().strip()
        if text and text not in sessions:
            sessions.append(text)
            
    return sessions

def delete(page, session_name):
    """Deletes a specific chat session from ChatGPT."""
    print(f"Attempting to delete ChatGPT session: {session_name}")
    
    try:
         page.wait_for_selector('nav[aria-label="Chat history"] a', timeout=10000)
    except Exception:
         print("Could not find chat history sidebar.")
         return False

    try:
         # Find all chat links and filter by text in Python to avoid XPath quote/encoding issues
         el = None
         max_scrolls = 15
         for _ in range(max_scrolls):
             links = page.query_selector_all('nav[aria-label="Chat history"] a')
             for link in links:
                  title_div = link.query_selector('.truncate')
                  if title_div and session_name in title_div.inner_text().strip():
                       el = link
                       break
             if el:
                 break
             
             # Instead of jumping aggressively to the last element, simulate a mouse scroll
             # over the list container to smoothly load the next batch of elements downward.
             if links:
                 box = links[-1].bounding_box()
                 if box:
                     page.mouse.move(box['x'] + box['width'] / 2, box['y'] + box['height'] / 2)
                     page.mouse.wheel(0, 800)
                     time.sleep(1)
                   
         if not el:
              print(f"Session '{session_name}' not found after scrolling.")
              return False

         # Force element into view manually and hover with force
         el.scroll_into_view_if_needed()
         time.sleep(0.5)
         el.hover(force=True)
         time.sleep(0.5)

         # The options button is rendered strictly INSIDE the anchor tag <a>.
         # Once hovered, the element appears in the DOM inside a .trailing div
         options_btn = el.query_selector('.__menu-item-trailing-btn, button[aria-label="Open conversation options"]')

         if not options_btn:
              print("Could not find options button.")
              return False
              
         # Ensure we click it (force=True required because of sticky headers intercepting clicks)
         options_btn.scroll_into_view_if_needed()
         options_btn.hover(force=True)
         time.sleep(0.2)
         options_btn.click(force=True)
         time.sleep(0.5)
         
         # Click "Delete" in the dropdown menu
         delete_menu_item = page.query_selector('//div[@role="menuitem" and (contains(text(), "Delete") or contains(text(), "Διαγραφ"))]')
         if delete_menu_item:
              delete_menu_item.click(force=True)
              time.sleep(0.5)
              
              # Confirm deletion with precise modal button selector
              confirm_btn = page.query_selector('button.btn-danger')
              if not confirm_btn:
                  # Try xpath fallback
                  confirm_btn = page.query_selector('//button[contains(@class, "btn-danger") and (contains(text(), "Delete") or contains(text(), "Διαγραφ"))]')
              
              if confirm_btn:
                   confirm_btn.click(force=True)
                   time.sleep(1)
                   return True
              else:
                   print("Could not find the confirmation delete button.")
         else:
              print("Could not find 'Delete' in options menu.")

    except Exception as e:
         print(f"Error during ChatGPT deletion sequence: {e}")
         
    return False

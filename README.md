# AI Chat Session Automator: Scraper & Deleter

A lightweight, local-first Python automation tool designed to scrape, filter, and mass-delete your historical chat sessions from the four major AI platforms: **ChatGPT, Gemini, Claude, and Grok**.

![Tinder UI Example](https://img.shields.io/badge/UI-Tinder_Style-ff69b4?style=flat-square)
![Playwright](https://img.shields.io/badge/Powered_by-Playwright-2EAD33?style=flat-square)
![CDP Auth](https://img.shields.io/badge/Auth_Bypass-CDP_Connection-blue?style=flat-square)

---

## ✨ Features

- **No Logins Required**: Bypasses captchas and 2FA by connecting directly to your *existing*, logged-in Google Chrome browser via the Chrome DevTools Protocol (CDP). 
- **Multi-Platform Support**: Specialized scraping and deletion DOM parsers for `chatgpt.com`, `gemini.google.com`, `claude.ai`, and `grok.com`.
- **Tinder-Style Filtering UI**: A beautifully crafted, glassmorphism local web app (Flask) that allows you to rapidly swipe "Keep" (Right 💚) or "Delete" (Left ❌) on scraped sessions.
- **Smart Auto-Scrolling**: Intelligently pans down the chat sidebars using native mouse-wheel events to trigger lazy-loaded historical chats, ensuring it never misses a target.

## 🛠️ Prerequisites

1. **Python 3.8+** installed.
2. **Google Chrome** installed.

## 🚀 Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/anestisal10/ai-chat-automator.git
   cd ai-chat-automator
   ```

2. **Create a virtual environment and install dependencies:**
   ```bash
   python -m venv venv
   # Windows:
   venv\\Scripts\\activate
   # macOS/Linux:
   source venv/bin/activate
   
   pip install -r requirements.txt
   ```

## 🎮 How to Use

The workflow requires three distinct steps: **Scrape -> Filter -> Delete**.

### Step 0: Open Chrome with CDP Enabled
Before running any scripts, you *must* launch your daily Chrome browser with the Remote Debugging Port exposed.

Close all existing Chrome windows, then run this in your terminal:
- **Windows:**
  ```cmd
  "C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 --user-data-dir="C:\ChromeAutomation"
  ```
- **macOS:**
  ```bash
  /Applications/Google\\ Chrome.app/Contents/MacOS/Google\\ Chrome --remote-debugging-port=9222
  ```

Once Chrome is open, ensure you open and are logged into ChatGPT, Gemini, Claude, and Grok on different tabs. (The bot will attempt to reuse existing open tabs to avoid refreshing).

### Step 1: Scrape Sessions
Run the scraper. The bot will seize control of your Chrome browser, visit each of the 4 AI sites, scroll through the sidebars, and scrape all visible chat titles.
```bash
python scrape_sessions.py
```
*This generates a `sessions_to_delete.json` file in your directory.*

### Step 2: Filter (The Tinder UI)
You likely don't want to delete *everything*, keep in the file only the ones you want to DELETE. Run the local filtering UI to review your scraped history (or let some AI agent modify the json file for you if you want to take the easy and dangerous route).
```bash
python filter_ui.py
```
Open `http://127.0.0.1:5000` in your browser. 
Use your **Right Arrow** to Keep a session (removes it from the pending JSON file) and your **Left Arrow** to Delete it (leaves it in the JSON file).

### Step 3: Delete the Trash
Once you've finished the UI review, close the Flask server (`Ctrl+C`) and dispatch the deleter bot.
```bash
python delete_sessions.py
```
The bot will read the remaining entries in `sessions_to_delete.json` and surgically navigate through each platform's DOM to permanently delete the unwanted chats (keep the cursor still and don't touch the mouse or keyboard, you can but its best not to).

## ⚠️ Disclaimer
This tool interacts with heavily dynamic, third-party DOMs (React, Angular). The CSS selectors and XPath queries used to locate the options and delete buttons are subject to break if OpenAI, Google, Anthropic, or xAI update their frontend UIs.

Currently stable as of **February 2026**.

## 📄 License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

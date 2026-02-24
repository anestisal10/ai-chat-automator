import sys
import json
import os

try:
    from flask import Flask, render_template_string, request, jsonify
except ImportError:
    print("\n[!] Flask is required for the Web UI.")
    print("Please run: pip install flask")
    print("Then try running this script again.\n")
    sys.exit(1)

app = Flask(__name__)
DATA_FILE = "sessions_to_delete.json"

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Chat Session Filter</title>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&display=swap" rel="stylesheet">
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: 'Outfit', sans-serif;
            background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
            color: #fff;
            height: 100vh;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            overflow: hidden;
        }
        
        .header {
            position: absolute;
            top: 30px;
            text-align: center;
            z-index: 10;
        }
        .header h1 {
            font-size: 2rem;
            font-weight: 800;
            background: -webkit-linear-gradient(45deg, #ff9a9e 0%, #fecfef 99%, #fecfef 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 5px;
        }
        .header p { color: #aaa; font-size: 0.9rem; }

        .app-container {
            position: relative;
            width: 100%;
            max-width: 400px;
            height: 550px;
            display: flex;
            align-items: center;
            justify-content: center;
            perspective: 1000px;
        }

        .card {
            position: absolute;
            width: 90%;
            height: 400px;
            background: rgba(255, 255, 255, 0.05);
            backdrop-filter: blur(20px);
            -webkit-backdrop-filter: blur(20px);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 24px;
            box-shadow: 0 15px 35px rgba(0, 0, 0, 0.5);
            display: flex;
            flex-direction: column;
            padding: 30px;
            transition: transform 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275), opacity 0.4s ease;
            transform-origin: center bottom;
            will-change: transform, opacity;
            z-index: 5;
        }

        .card.swiped-left {
            transform: translateX(-150%) rotate(-30deg) !important;
            opacity: 0;
        }

        .card.swiped-right {
            transform: translateX(150%) rotate(30deg) !important;
            opacity: 0;
        }

        .badge {
            align-self: flex-start;
            padding: 6px 14px;
            border-radius: 50px;
            font-size: 0.75rem;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-bottom: auto;
        }
        
        .badge.chatgpt { background: rgba(16, 163, 127, 0.2); color: #10a37f; border: 1px solid rgba(16, 163, 127, 0.5); }
        .badge.gemini { background: rgba(26, 115, 232, 0.2); color: #8bb4f6; border: 1px solid rgba(26, 115, 232, 0.5); }
        .badge.claude { background: rgba(214, 92, 74, 0.2); color: #d65c4a; border: 1px solid rgba(214, 92, 74, 0.5); }
        .badge.grok { background: rgba(153, 50, 204, 0.2); color: #c063f9; border: 1px solid rgba(153, 50, 204, 0.5); }
        

        .session-title {
            font-size: 1.8rem;
            font-weight: 600;
            line-height: 1.3;
            margin-bottom: 20px;
            margin-top: auto;
            word-wrap: break-word;
            display: -webkit-box;
            -webkit-line-clamp: 6;
            -webkit-box-orient: vertical;
            overflow: hidden;
            text-overflow: ellipsis;
        }

        .controls {
            display: flex;
            justify-content: center;
            gap: 25px;
            margin-top: 30px;
            z-index: 10;
        }

        .btn {
            width: 70px;
            height: 70px;
            border-radius: 50%;
            border: none;
            display: flex;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            box-shadow: 0 10px 25px rgba(0,0,0,0.3);
            transition: all 0.2s ease;
            font-size: 28px;
        }
        
        .btn:hover { transform: scale(1.1); }
        .btn:active { transform: scale(0.95); }

        .btn-keep {
            background: linear-gradient(135deg, #11998e, #38ef7d);
            color: white;
        }

        .btn-delete {
            background: linear-gradient(135deg, #cb2d3e, #ef473a);
            color: white;
        }

        #empty-state {
            display: none;
            text-align: center;
            animation: fadeIn 0.5s ease forwards;
        }
        
        #empty-state h2 { font-size: 2.5rem; margin-bottom: 10px; color: #38ef7d; }
        #empty-state p { color: #ccc; font-size: 1.1rem; margin-bottom: 30px; }
        .btn-finish {
            background: rgba(255, 255, 255, 0.1);
            border: 1px solid rgba(255, 255, 255, 0.2);
            color: white;
            padding: 12px 24px;
            border-radius: 50px;
            font-size: 1rem;
            text-decoration: none;
            font-weight: 600;
            transition: all 0.2s;
            cursor: pointer;
        }
        .btn-finish:hover {
            background: rgba(255, 255, 255, 0.2);
        }

        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(20px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        /* Dynamic Stack underlying styling */
        .card-next {
            transform: scale(0.95) translateY(20px);
            opacity: 0.6;
            z-index: 4;
            pointer-events: none;
        }
    </style>
</head>
<body>

    <div class="header" id="header-el">
        <h1>InstaWrap</h1>
        <p id="counter">Loading...</p>
    </div>

    <div class="app-container" id="app">
        <!-- Cards will be injected here -->
    </div>

    <div id="controls-el" class="controls">
        <button class="btn btn-keep" title="Keep this session!" onclick="handleAction('keep')">💚</button>
        <button class="btn btn-delete" title="Mark for Deletion" onclick="handleAction('delete')">❌</button>
    </div>

    <div id="empty-state">
        <h2>All Done! 🎉</h2>
        <p>You've reviewed all scraped sessions.</p>
        <p>Close this window and run <code>python delete_sessions.py</code> in your terminal.</p>
        <br><br>
        <button class="btn-finish" onclick="window.close()">Close UI</button>
    </div>

    <script>
        let sessions = {{ sessions | tojson }};
        let currentIndex = 0;
        
        const appEl = document.getElementById('app');
        const counterEl = document.getElementById('counter');
        const headerEl = document.getElementById('header-el');
        const controlsEl = document.getElementById('controls-el');
        const emptyStateEl = document.getElementById('empty-state');

        function renderCards() {
            if (currentIndex >= sessions.length) {
                appEl.style.display = 'none';
                controlsEl.style.display = 'none';
                headerEl.style.display = 'none';
                emptyStateEl.style.display = 'block';
                return;
            }

            counterEl.innerText = `${currentIndex + 1} of ${sessions.length} Sessions`;

            // We only need to render the top card and the one strictly beneath it
            const topItem = sessions[currentIndex];
            const nextItem = sessions[currentIndex + 1];

            let html = '';
            
            // Next card (rendered beneath)
            if (nextItem) {
                html += `
                <div class="card card-next" id="card-next">
                    <div class="badge ${nextItem.service}">${nextItem.service}</div>
                    <div class="session-title">${nextItem.name}</div>
                </div>
                `;
            }
            
            // Top card
            html += `
            <div class="card" id="card-top">
                <div class="badge ${topItem.service}">${topItem.service}</div>
                <div class="session-title">${topItem.name}</div>
            </div>
            `;

            appEl.innerHTML = html;
        }

        function handleAction(actionType) {
            const card = document.getElementById('card-top');
            if (!card) return;

            const item = sessions[currentIndex];
            
            // Animate swipe
            if (actionType === 'keep') {
                card.classList.add('swiped-right'); // Keep -> right (save from deletion)
                
                // Call API to remove from JSON (since it's 'to delete' JSON)
                fetch('/api/keep', { // Fire and forget for instant UI response
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify(item)
                });

            } else {
                card.classList.add('swiped-left'); // Delete -> left (throw it in the trash / keep in file)
                // We don't need an API call for 'delete' because leaving it in the file means it WILL be deleted by the bot.
            }

            // Bring next card to front
            const nextCard = document.getElementById('card-next');
            if(nextCard) {
                nextCard.style.transform = 'scale(1) translateY(0)';
                nextCard.style.opacity = '1';
                nextCard.style.transition = 'all 0.4s ease';
            }

            // Wait for animation to finish
            setTimeout(() => {
                currentIndex++;
                renderCards();
            }, 300);
        }

        // INIT
        renderCards();
        
        // Key bindings
        document.addEventListener('keydown', function(event) {
            if (currentIndex >= sessions.length) return;
            if (event.key === 'ArrowRight') {
                handleAction('keep');
            } else if (event.key === 'ArrowLeft') {
                handleAction('delete');
            }
        });
    </script>
</body>
</html>
"""

def get_flat_sessions():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError:
            data = {}
            
    flat = []
    for service, names in data.items():
        for name in names:
            flat.append({"service": service, "name": name})
    return flat

@app.route('/')
def index():
    sessions = get_flat_sessions()
    return render_template_string(HTML_TEMPLATE, sessions=sessions)

@app.route('/api/keep', methods=['POST'])
def api_keep():
    # Keep means REMOVE from the deletion queue (sessions_to_delete.json)
    req_data = request.json
    service = req_data.get('service')
    name = req_data.get('name')
    
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            file_data = json.load(f)
            
        if service in file_data and name in file_data[service]:
            file_data[service].remove(name)
            
            with open(DATA_FILE, 'w', encoding='utf-8') as f:
                json.dump(file_data, f, ensure_ascii=False, indent=4)
                
    return jsonify({"status": "success"})


if __name__ == '__main__':
    print("------------------------------------------")
    print("Starting Filter UI Server...")
    print("Open your browser to: http://127.0.0.1:5000")
    print("------------------------------------------")
    app.run(debug=True, port=5000)


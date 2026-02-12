import os
import json
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

CONFIG_FILE = "/share/vnc_target.txt"
OPTIONS_FILE = "/data/options.json"
HISTORY_FILE = "/data/vnc_history.json"

def get_redirect_path():
    # Load the target ingress path from the add-on configuration
    try:
        if os.path.exists(OPTIONS_FILE):
            with open(OPTIONS_FILE, 'r') as f:
                options = json.load(f)
                return options.get("target_ingress_path", "")
    except Exception:
        pass
    return ""

def get_history():
    # Load connection history from file
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, 'r') as f:
                return json.load(f)
        except Exception:
            return []
    return []

def save_history(ip, port):
    # Save a new connection to history, keeping only unique 4x4 (16) most recent
    history = get_history()
    entry = {"ip": ip, "port": port}
    
    # Remove if exists to move it to the top
    history = [h for h in history if not (h['ip'] == ip and h['port'] == port)]
    history.insert(0, entry)
    
    with open(HISTORY_FILE, 'w') as f:
        json.dump(history[:16], f)

class RedirectHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed_path = urlparse(self.path)
        query_components = parse_qs(parsed_path.query)
        
        ip = query_components.get("ip", [None])[0]
        port = query_components.get("port", [None])[0]

        if ip and port:
            new_target = f"{ip}:{port}"
            try:
                # Save target for VNC client and update history
                with open(CONFIG_FILE, "w") as f:
                    f.write(new_target)
                
                save_history(ip, port)
                
                time.sleep(1)
                
                redirect_url = get_redirect_path()
                self.send_response(302)
                self.send_header('Location', redirect_url)
                self.end_headers()
                return
            except Exception as e:
                self.send_response(500)
                self.end_headers()
                self.wfile.write(f"Error: {str(e)}".encode())
                return

        # Generate Recent Connections HTML
        history = get_history()
        history_html = ""
        for item in history:
            history_html += f"""
            <a href="?ip={item['ip']}&port={item['port']}" class="history-card">
                <div class="ip">{item['ip']}</div>
                <div class="port">:{item['port']}</div>
            </a>
            """

        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        
        html_gui = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>VNC Connect</title>
            <style>
                body {{ font-family: 'Segoe UI', sans-serif; background: #1a1a1a; color: white; display: flex; flex-direction: column; align-items: center; padding-top: 50px; margin: 0; }}
                .container {{ width: 90%; max-width: 800px; }}
                .card {{ background: #2d2d2d; padding: 2rem; border-radius: 12px; box-shadow: 0 10px 25px rgba(0,0,0,0.5); margin-bottom: 2rem; }}
                input {{ width: 100%; padding: 12px; margin: 10px 0 20px 0; border-radius: 6px; border: 1px solid #444; background: #1a1a1a; color: white; box-sizing: border-box; }}
                button {{ width: 100%; padding: 12px; background: #0078d4; color: white; border: none; border-radius: 6px; cursor: pointer; font-weight: bold; font-size: 1rem; }}
                button:hover {{ background: #005a9e; }}
                h2 {{ margin-top: 0; color: #aaa; font-size: 0.9rem; text-transform: uppercase; letter-spacing: 1px; }}
                
                .grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 15px; }}
                .history-card {{ background: #2d2d2d; padding: 15px; border-radius: 8px; text-decoration: none; color: white; border: 1px solid #444; transition: 0.2s; text-align: center; }}
                .history-card:hover {{ background: #3d3d3d; border-color: #0078d4; transform: translateY(-2px); }}
                .history-card .ip {{ font-weight: bold; font-size: 1.1rem; }}
                .history-card .port {{ color: #888; font-size: 0.9rem; }}

                @media (max-width: 600px) {{ .grid {{ grid-template-columns: repeat(2, 1fr); }} }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="card">
                    <h2>Manual Connection</h2>
                    <form method="get">
                        <input type="text" name="ip" placeholder="Target IP (e.g. 192.168.1.50)" required>
                        <input type="text" name="port" placeholder="Port (e.g. 5900)" required>
                        <button type="submit">CONNECT NOW</button>
                    </form>
                </div>

                <h2>Recent Connections</h2>
                <div class="grid">
                    {history_html if history_html else '<p style="color:#666">No history yet.</p>'}
                </div>
            </div>
        </body>
        </html>
        """
        self.wfile.write(html_gui.encode())

if __name__ == "__main__":
    server = HTTPServer(('0.0.0.0', 8090), RedirectHandler)
    server.serve_forever()

import subprocess
import http.server
import socketserver
import os
import json
import urllib.parse

# Path to the wallpaper folder
wallpaper_path = r'c:\Users\LOQ\AppData\Local\Packages\12030rocksdanister.LivelyWallpaper_97hta09mmv6hy\LocalCache\Local\Lively Wallpaper\Library\wallpapers\ptpcxvcd.hlz'

# Manually set the wallpaper using Lively command line before running this script
# Run: Lively.exe setwp --file "c:\Users\LOQ\AppData\Local\Packages\12030rocksdanister.LivelyWallpaper_97hta09mmv6hy\LocalCache\Local\Lively Wallpaper\Library\wallpapers\ptpcxvcd.hlz"
# Or find the path to Lively.exe and adjust the command

# subprocess.run(['Lively.exe', 'setwp', '--file', wallpaper_path])  # Commented out

# Load config
config_path = os.path.join(os.path.dirname(__file__), 'config.json')
with open(config_path, 'r') as f:
    config = json.load(f)

sequence = config.get('sequence', [])
folder_path = config.get('folder', '')

# Global to track current sequence
current_sequence = []

# Handler for HTTP requests
class ClickHandler(http.server.BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

    def do_POST(self):
        global current_sequence
        if self.path.startswith('/click'):
            # Parse query string
            query = urllib.parse.urlparse(self.path).query
            params = urllib.parse.parse_qs(query)
            num = params.get('num', [None])[0]
            if num:
                if num in sequence:
                    index = len(current_sequence)
                    if index < len(sequence) and num == sequence[index]:
                        current_sequence.append(num)
                        if len(current_sequence) == len(sequence):
                            # Sequence complete, open folder
                            try:
                                if not os.path.exists(folder_path):
                                    os.makedirs(folder_path)
                                os.startfile(folder_path)
                                self.send_response(200)
                                self.send_header('Access-Control-Allow-Origin', '*')
                                self.send_header('Content-type', 'text/plain')
                                self.end_headers()
                                self.wfile.write(b'Folder opened')
                            except Exception as e:
                                print(f"Error opening folder: {e}")
                                self.send_response(500)
                                self.send_header('Access-Control-Allow-Origin', '*')
                                self.send_header('Content-type', 'text/plain')
                                self.end_headers()
                                self.wfile.write(b'Error opening folder')
                            current_sequence = []  # Reset
                        else:
                            # Sequence in progress
                            self.send_response(200)
                            self.send_header('Access-Control-Allow-Origin', '*')
                            self.send_header('Content-type', 'text/plain')
                            self.end_headers()
                            self.wfile.write(b'Sequence step {}/{}'.format(len(current_sequence), len(sequence)))
                    else:
                        # Wrong step, reset
                        current_sequence = []
                        self.send_response(200)
                        self.send_header('Access-Control-Allow-Origin', '*')
                        self.send_header('Content-type', 'text/plain')
                        self.end_headers()
                        self.wfile.write(b'Wrong sequence, reset')
                else:
                    # Num not in sequence
                    self.send_response(200)
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.send_header('Content-type', 'text/plain')
                    self.end_headers()
                    self.wfile.write(b'Not in sequence')
            else:
                self.send_response(400)
                self.send_header('Access-Control-Allow-Origin', '*')
                self.send_header('Content-type', 'text/plain')
                self.end_headers()
                self.wfile.write(b'Missing atomic number')

# Run the server on port 8080
with socketserver.TCPServer(("0.0.0.0", 8080), ClickHandler) as httpd:
    print("Server running on port 8080. Click elements in the wallpaper to open their configured folders.")
    httpd.serve_forever()

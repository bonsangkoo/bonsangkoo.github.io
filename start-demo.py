#!/usr/bin/env python3
"""
Demo startup script for Revit LLM UI
This script demonstrates the application structure without requiring full dependencies
"""

import os
import sys
import json
import time
from http.server import HTTPServer, SimpleHTTPRequestHandler
import threading
import webbrowser

class DemoHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=os.getcwd(), **kwargs)
    
    def do_POST(self):
        """Handle POST requests for demo API endpoints"""
        if self.path.startswith('/api/'):
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
            self.send_header('Access-Control-Allow-Headers', 'Content-Type')
            self.end_headers()
            
            # Demo responses
            if '/api/generate-command' in self.path:
                demo_response = {
                    "success": True,
                    "command": """# Create a wall in Revit
import clr
clr.AddReference('RevitAPI')
from Autodesk.Revit.DB import *

# Get the active document
doc = __revit__.ActiveUIDocument.Document

# Create wall points
start_point = XYZ(0, 0, 0)
end_point = XYZ(10, 0, 0)

# Create a transaction
with Transaction(doc, "Create Wall") as t:
    t.Start()
    
    # Create the wall
    line = Line.CreateBound(start_point, end_point)
    wall = Wall.Create(doc, line, Level.GetLevel(1).Id, False)
    
    t.Commit()

print("Wall created successfully!")""",
                    "explanation": "This code creates a wall in Revit from point (0,0,0) to (10,0,0) using the Revit API. It uses a transaction to safely modify the model and creates the wall on Level 1."
                }
            elif '/api/execute-command' in self.path:
                demo_response = {
                    "success": True,
                    "message": "Command executed successfully (demo mode)",
                    "element_id": "demo_wall_123"
                }
            else:
                demo_response = {"success": False, "error": "Unknown endpoint"}
            
            self.wfile.write(json.dumps(demo_response).encode())
        else:
            super().do_POST()
    
    def do_GET(self):
        """Handle GET requests"""
        if self.path.startswith('/api/') or self.path == '/health':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            if self.path == '/health':
                response = {
                    "status": "healthy",
                    "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
                    "revit_connected": False,
                    "llm_available": True,
                    "mode": "demo"
                }
            elif '/api/revit/status' in self.path:
                response = {
                    "connected": False,
                    "revit_version": "Demo Mode",
                    "has_active_document": False,
                    "document_name": None
                }
            else:
                response = {"error": "Unknown endpoint"}
            
            self.wfile.write(json.dumps(response).encode())
        else:
            super().do_GET()
    
    def do_OPTIONS(self):
        """Handle CORS preflight requests"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

def create_demo_index():
    """Create a demo index.html that showcases the application"""
    demo_html = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Revit LLM Assistant - Demo</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', sans-serif;
            margin: 0;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            color: #333;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 12px;
            padding: 30px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.1);
        }
        .header {
            text-align: center;
            margin-bottom: 40px;
        }
        .header h1 {
            color: #667eea;
            margin-bottom: 10px;
        }
        .demo-badge {
            background: #ffa500;
            color: white;
            padding: 5px 15px;
            border-radius: 20px;
            font-size: 0.9em;
            font-weight: bold;
        }
        .features {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin: 40px 0;
        }
        .feature {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            border-left: 4px solid #667eea;
        }
        .feature h3 {
            margin-top: 0;
            color: #667eea;
        }
        .code-block {
            background: #f8f9fa;
            border: 1px solid #e9ecef;
            border-radius: 8px;
            padding: 20px;
            margin: 20px 0;
            overflow-x: auto;
        }
        .code-block pre {
            margin: 0;
            font-family: 'Monaco', 'Menlo', monospace;
            font-size: 0.9em;
            line-height: 1.4;
        }
        .chat-demo {
            background: #f8f9fa;
            border-radius: 8px;
            padding: 20px;
            margin: 20px 0;
        }
        .message {
            margin: 10px 0;
            padding: 10px;
            border-radius: 8px;
        }
        .user-message {
            background: #667eea;
            color: white;
            margin-left: 50px;
        }
        .ai-message {
            background: white;
            border: 1px solid #e9ecef;
            margin-right: 50px;
        }
        .setup-instructions {
            background: #e7f3ff;
            border: 1px solid #b3d9ff;
            border-radius: 8px;
            padding: 20px;
            margin: 20px 0;
        }
        .warning {
            background: #fff3cd;
            border: 1px solid #ffeaa7;
            border-radius: 8px;
            padding: 15px;
            margin: 20px 0;
            color: #856404;
        }
        .success {
            background: #d4edda;
            border: 1px solid #c3e6cb;
            border-radius: 8px;
            padding: 15px;
            margin: 20px 0;
            color: #155724;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🤖 Revit LLM Assistant</h1>
            <div class="demo-badge">DEMO MODE</div>
            <p>AI-powered natural language interface for Autodesk Revit</p>
        </div>

        <div class="success">
            <h3>✅ Project Successfully Created!</h3>
            <p>Your Revit LLM UI application has been set up with all the necessary components.</p>
        </div>

        <div class="features">
            <div class="feature">
                <h3>🎯 Natural Language Commands</h3>
                <p>Describe what you want to build in plain English, and the AI will generate the corresponding Revit API code.</p>
            </div>
            
            <div class="feature">
                <h3>🔗 Revit Integration</h3>
                <p>Direct integration with Autodesk Revit through pyRevit for real-time command execution.</p>
            </div>
            
            <div class="feature">
                <h3>🤖 Multiple AI Providers</h3>
                <p>Support for OpenAI GPT models and Anthropic Claude for flexible AI assistance.</p>
            </div>
            
            <div class="feature">
                <h3>💬 Modern Chat Interface</h3>
                <p>Beautiful, responsive React frontend with real-time communication and command visualization.</p>
            </div>
        </div>

        <h2>📝 Example Interaction</h2>
        <div class="chat-demo">
            <div class="message user-message">
                <strong>You:</strong> Create a wall from point (0,0,0) to (10,0,0) with height 3 meters
            </div>
            <div class="message ai-message">
                <strong>AI Assistant:</strong> I'll help you create a wall in Revit. Here's the generated code:
                <div class="code-block">
                    <pre># Create a wall in Revit
import clr
clr.AddReference('RevitAPI')
from Autodesk.Revit.DB import *

# Get the active document
doc = __revit__.ActiveUIDocument.Document

# Create wall points
start_point = XYZ(0, 0, 0)
end_point = XYZ(10, 0, 0)

# Create a transaction
with Transaction(doc, "Create Wall") as t:
    t.Start()
    
    # Create the wall
    line = Line.CreateBound(start_point, end_point)
    wall = Wall.Create(doc, line, Level.GetLevel(1).Id, False)
    
    t.Commit()

print("Wall created successfully!")</pre>
                </div>
                <p>This code creates a wall from (0,0,0) to (10,0,0) using the Revit API. Click "Execute" to run it in Revit!</p>
            </div>
        </div>

        <h2>🚀 Getting Started</h2>
        
        <div class="setup-instructions">
            <h3>1. Set up API Keys</h3>
            <p>Create a <code>.env</code> file in the project root and add your API keys:</p>
            <div class="code-block">
                <pre># .env file
OPENAI_API_KEY=your_openai_api_key_here
ANTHROPIC_API_KEY=your_anthropic_api_key_here</pre>
            </div>
        </div>

        <div class="setup-instructions">
            <h3>2. Install Dependencies</h3>
            <p>Install the required dependencies for both backend and frontend:</p>
            <div class="code-block">
                <pre># Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\\Scripts\\activate

# Install Python dependencies
pip install -r requirements.txt

# Install Node.js dependencies
npm install</pre>
            </div>
        </div>

        <div class="setup-instructions">
            <h3>3. Start the Application</h3>
            <p>Start both the backend and frontend servers:</p>
            <div class="code-block">
                <pre># Terminal 1: Start backend
source venv/bin/activate
python backend/main.py

# Terminal 2: Start frontend
npm run dev</pre>
            </div>
            <p>Then open <a href="http://localhost:5173" target="_blank">http://localhost:5173</a> in your browser.</p>
        </div>

        <div class="setup-instructions">
            <h3>4. Install Revit Integration</h3>
            <p>For full functionality, install pyRevit:</p>
            <ul>
                <li>Download pyRevit from <a href="https://pyrevit.com" target="_blank">pyrevit.com</a></li>
                <li>Run the installer and restart Revit</li>
                <li>Open a Revit project</li>
                <li>The application will auto-detect the connection</li>
            </ul>
        </div>

        <h2>📋 Project Structure</h2>
        <div class="code-block">
            <pre>revit-llm-ui/
├── backend/
│   ├── main.py              # FastAPI server
│   ├── llm_service.py       # LLM integration (OpenAI, Anthropic)
│   └── revit_service.py     # Revit API interface
├── src/
│   ├── components/          # React components
│   ├── hooks/              # Custom React hooks
│   ├── App.tsx             # Main React application
│   └── main.tsx            # React entry point
├── requirements.txt         # Python dependencies
├── package.json            # Node.js dependencies
├── setup.py                # Automated setup script
└── README.md               # Comprehensive documentation</pre>
        </div>

        <h2>🎯 Supported Commands</h2>
        <p>Try these example commands once the application is running:</p>
        <ul>
            <li><strong>"Create a wall between these two points"</strong></li>
            <li><strong>"Add a door to the selected wall"</strong></li>
            <li><strong>"Change all wall heights to 4 meters"</strong></li>
            <li><strong>"Create a rectangular room 5x4 meters"</strong></li>
            <li><strong>"List all windows in the project"</strong></li>
            <li><strong>"Generate a floor plan view"</strong></li>
        </ul>

        <div class="warning">
            <strong>⚠️ Note:</strong> This is a demo page showing the project structure. To use the full application, follow the setup instructions above.
        </div>

        <h2>📖 Documentation</h2>
        <p>For detailed documentation, API reference, and troubleshooting, see the <code>README.md</code> file.</p>
        
        <p style="text-align: center; margin-top: 40px; color: #666;">
            Built with ❤️ using FastAPI, React, and AI
        </p>
    </div>
</body>
</html>"""
    
    with open('demo.html', 'w') as f:
        f.write(demo_html)

def main():
    """Start the demo server"""
    print("🚀 Starting Revit LLM UI Demo")
    print("=" * 50)
    
    # Create demo HTML file
    create_demo_index()
    
    # Start the demo server
    port = 8080
    server = HTTPServer(('localhost', port), DemoHandler)
    
    print(f"✅ Demo server starting on http://localhost:{port}")
    print(f"📄 Demo page: http://localhost:{port}/demo.html")
    print("⚠️  This is a demo mode - install dependencies for full functionality")
    print("\nPress Ctrl+C to stop the server")
    
    # Try to open browser
    try:
        def open_browser():
            time.sleep(1)
            webbrowser.open(f'http://localhost:{port}/demo.html')
        
        threading.Thread(target=open_browser, daemon=True).start()
    except:
        pass
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n\n👋 Demo server stopped")
        server.shutdown()

if __name__ == "__main__":
    main()
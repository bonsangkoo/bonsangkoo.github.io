# Revit LLM Assistant

A modern web-based interface that uses Large Language Models (LLMs) to generate and execute Revit commands through natural language interactions.

![Revit LLM Assistant](https://img.shields.io/badge/Python-3.8+-blue.svg) ![React](https://img.shields.io/badge/React-18+-green.svg) ![FastAPI](https://img.shields.io/badge/FastAPI-Latest-red.svg)

## Features

- **🤖 AI-Powered Command Generation**: Use OpenAI GPT or Anthropic Claude to generate Revit API commands from natural language
- **💬 Interactive Chat Interface**: Modern, responsive chat UI for seamless interaction
- **🔗 Real-time Revit Integration**: Execute generated commands directly in Revit through pyRevit
- **⚙️ Multiple LLM Providers**: Support for OpenAI and Anthropic APIs
- **📊 Status Monitoring**: Real-time connection status and project information
- **🎨 Modern UI**: Beautiful, responsive design with dark/light theme support
- **🔒 Safe Execution**: Command review and confirmation before execution

## Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   React Frontend│    │  FastAPI Backend │    │   Revit + pyRevit│
│                 │    │                  │    │                 │
│  - Chat UI      │◄──►│  - LLM Service   │◄──►│  - API Execution│
│  - Command View │    │  - Revit Service │    │  - Model Access │
│  - Settings     │    │  - WebSocket     │    │  - Real-time    │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

## Quick Start

### Prerequisites

- **Python 3.8+**
- **Node.js 16+**
- **Autodesk Revit** (2021-2024)
- **pyRevit** add-in
- **OpenAI API Key** and/or **Anthropic API Key**

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd revit-llm-ui
   ```

2. **Set up the backend**
   ```bash
   # Install Python dependencies
   pip install -r requirements.txt
   ```

3. **Set up the frontend**
   ```bash
   # Install Node.js dependencies
   npm install
   ```

4. **Configure API Keys**
   ```bash
   # Copy the example environment file
   cp .env.example .env
   
   # Edit .env and add your API keys
   OPENAI_API_KEY=your_openai_api_key_here
   ANTHROPIC_API_KEY=your_anthropic_api_key_here
   ```

5. **Start the application**
   ```bash
   # Start the backend (in one terminal)
   python backend/main.py
   
   # Start the frontend (in another terminal)
   npm run dev
   ```

6. **Open your browser**
   Navigate to `http://localhost:5173` to access the application.

## Usage

### Basic Commands

Try these example commands in the chat interface:

- **"Create a wall from (0,0,0) to (10,0,0) with height 3 meters"**
- **"Add a door to the selected wall"**
- **"Change the height of all walls to 4 meters"**
- **"Create a rectangular room 5x4 meters"**
- **"List all windows in the project"**

### Advanced Features

#### Settings Panel
- **LLM Provider**: Choose between OpenAI and Anthropic
- **Model Selection**: Select specific models (GPT-4, Claude-3, etc.)
- **Auto-execution**: Enable automatic execution of safe commands

#### Command Review
- All generated commands are displayed with syntax highlighting
- Copy commands to clipboard for manual execution
- Safety warnings for potentially destructive operations

#### Real-time Status
- Connection status to Revit
- Active document information
- Backend health monitoring

## API Documentation

### Backend Endpoints

#### Generate Command
```http
POST /api/generate-command
Content-Type: application/json

{
  "prompt": "Create a wall",
  "llm_provider": "openai",
  "model": "gpt-4"
}
```

#### Execute Command
```http
POST /api/execute-command
Content-Type: application/json

{
  "command_type": "python_script",
  "parameters": {"code": "..."},
  "description": "User generated command"
}
```

#### Health Check
```http
GET /health
```

#### Revit Status
```http
GET /api/revit/status
```

### WebSocket Events

Connect to `/ws` for real-time updates:

```javascript
const ws = new WebSocket('ws://localhost:8000/ws');

// Send command request
ws.send(JSON.stringify({
  type: 'command_request',
  prompt: 'Create a wall',
  provider: 'openai'
}));
```

## Development

### Project Structure

```
revit-llm-ui/
├── backend/
│   ├── main.py              # FastAPI server
│   ├── llm_service.py       # LLM integration
│   └── revit_service.py     # Revit API interface
├── src/
│   ├── components/          # React components
│   ├── hooks/              # Custom React hooks
│   ├── App.tsx             # Main React app
│   └── main.tsx            # React entry point
├── requirements.txt         # Python dependencies
├── package.json            # Node.js dependencies
└── README.md
```

### Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes and add tests
4. Commit your changes: `git commit -am 'Add some feature'`
5. Push to the branch: `git push origin feature-name`
6. Submit a pull request

### Running Tests

```bash
# Backend tests
python -m pytest backend/tests/

# Frontend tests
npm run test
```

## Deployment

### Production Build

```bash
# Build frontend
npm run build

# Start production server
python backend/main.py
```

The built frontend will be served by the FastAPI backend.

### Docker Deployment

```bash
# Build Docker image
docker build -t revit-llm-ui .

# Run container
docker run -p 8000:8000 \
  -e OPENAI_API_KEY=your_key \
  -e ANTHROPIC_API_KEY=your_key \
  revit-llm-ui
```

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key | - |
| `ANTHROPIC_API_KEY` | Anthropic API key | - |
| `HOST` | Server host | `0.0.0.0` |
| `PORT` | Server port | `8000` |
| `DEBUG` | Debug mode | `false` |
| `REVIT_VERSION` | Target Revit version | `2024` |

### Revit Integration Setup

1. **Install pyRevit**
   - Download from [pyRevit.com](https://pyrevit.com)
   - Run the installer and restart Revit

2. **Configure Connection**
   - Open Revit
   - Load a project or create a new one
   - The application will auto-detect the connection

3. **Troubleshooting**
   - Ensure Revit is running before starting the backend
   - Check Windows Firewall settings
   - Verify pyRevit installation in Revit Add-ins tab

## Supported Revit Operations

### Element Creation
- Walls, floors, ceilings, roofs
- Doors, windows, components
- Rooms, areas, spaces
- Structural elements

### Element Modification
- Parameter changes
- Geometry updates
- Material assignments
- Type modifications

### Project Analysis
- Element queries and filtering
- Parameter extraction
- Quantity calculations
- Report generation

### Advanced Operations
- Family creation and loading
- View creation and management
- Sheet generation
- Export operations

## Security Considerations

- **API Key Protection**: Store keys securely and never commit them to version control
- **Command Validation**: All generated commands are validated before execution
- **User Confirmation**: Destructive operations require explicit user confirmation
- **Sandboxed Execution**: Commands run in controlled Revit API context

## Troubleshooting

### Common Issues

#### "Revit Connection Failed"
- Ensure Revit is running
- Check pyRevit installation
- Verify firewall settings
- Restart both Revit and the backend

#### "LLM API Error"
- Verify API keys in `.env` file
- Check internet connection
- Ensure sufficient API credits
- Try different model/provider

#### "Command Execution Failed"
- Review generated code for syntax errors
- Check Revit document state
- Verify element selections
- Ensure proper transaction context

### Debug Mode

Enable debug logging:
```bash
export DEBUG=true
python backend/main.py
```

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

- **Issues**: [GitHub Issues](https://github.com/your-repo/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-repo/discussions)
- **Documentation**: [Wiki](https://github.com/your-repo/wiki)

## Acknowledgments

- **Autodesk Revit API** for providing the foundation
- **pyRevit** for excellent Revit Python integration
- **OpenAI** and **Anthropic** for AI capabilities
- **FastAPI** and **React** for the technical stack

# Status Monitor

A Flask-based REST API with real-time OpenAI / Other products status monitoring capabilities.

## Features

- 🔍 **Real-time monitoring** of OpenAI status page
- 🚨 **Instant alerts** when incidents occur or status changes
- 🌐 **REST API** to query current status programmatically
- 📊 **Multi-service support** (extensible to 100+ services)
- ⚡ **Async/await** powered for efficient polling

## Project Structure

```
monitorstatuspage/
├── app/
│   ├── __init__.py       # Flask app factory
│   ├── routes.py         # API routes/endpoints
│   ├── monitor.py        # Status monitoring logic
│   ├── models.py         # Data models
│   ├── services.py       # Business logic
│   └── utils.py          # Utility functions
├── run.py                # Application entry point (with background monitor)
├── monitor_standalone.py # Standalone monitor (no Flask)
├── requirements.txt      # Python dependencies
├── .env.example          # Example environment variables
├── .gitignore           # Git ignore rules
└── README.md            # This file
```

## Setup

1. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Create a `.env` file:
```bash
cp .env.example .env
```

4. Update the `.env` file with your configuration:
```env
SECRET_KEY=your-secret-key-here
FLASK_ENV=development
PORT=5000
ENABLE_MONITOR=true
MONITOR_TYPE=multi  # Options: 'openai' (single service) or 'multi' (multiple services)
```

## Running the Application

### Option 1: Flask API with Background Monitor (Recommended)

This runs both the Flask API and the status monitor in the background:

```bash
python run.py
```

The monitor will automatically start in a background thread and continuously check for status updates every 30 seconds.

### Option 2: Standalone Monitor Only

If you only want to run the monitor without the Flask API:

```bash
python monitor_standalone.py
```

### Option 3: Production with Gunicorn

```bash
gunicorn -w 4 -b 0.0.0.0:5000 "app:create_app()"
```

**Note:** Background monitoring in Gunicorn may require additional configuration for worker processes.

```

## Monitor Configuration

The monitor can be configured via environment variables:

- `ENABLE_MONITOR` - Set to `true` to enable background monitoring (default: `true`)
- `MONITOR_TYPE` - Set to `openai` for single service or `multi` for multiple services (default: `multi`)

### Single Service Monitor
Monitors OpenAI status page only, polling every 30 seconds.

Set `MONITOR_TYPE=openai` in your `.env` file.

### Multi-Service Monitor (Default)
Monitors multiple status pages simultaneously:
- **OpenAI** - ChatGPT API, Completions, Embeddings, etc.
- **Google Cloud** - Google Cloud Platform services
- **GitHub** - GitHub services and API
- **Cloudflare** - Cloudflare services API

The monitor checks all enabled services every 30 seconds and outputs alerts in the format:
```
[timestamp] Product: Service Name
Status: Brief status message
```

You can customize which services are enabled by editing `run.py` or `monitor_standalone.py`:

```python
# Disable specific services
multi_tracker.enable_service('github', False)  # Disable GitHub
multi_tracker.enable_service('google_cloud', False)  # Disable Google Cloud
```

To add more services, extend the `MultiServiceStatusTracker` class in `app/monitor.py`.

## Monitor Output

The monitor outputs clean, structured alerts in the following format:

```
[2025-11-06 14:30:00] Product: OpenAI API - Chat Completions
Status: Investigating reports of increased latency with API responses.

[2025-11-06 14:32:15] Product: GitHub - GitHub Services
Status: We are investigating reports of degraded performance.

[2025-11-06 14:35:00] Product: Google Cloud - Compute Engine
Status: Service disruption in us-central1 region.
```

Each alert includes:
- **Timestamp** - When the alert was detected
- **Product** - The affected service name
- **Status** - A concise description of the issue

## Testing
test_setup.txt has basic unit testing setup

3. Watch the console output for monitor alerts

## Dependencies

- **Flask** - Web framework
- **Flask-CORS** - Cross-origin support
- **aiohttp** - Async HTTP client
- **asyncio** - Async programming support
- **requests** - Synchronous HTTP client
- **python-dotenv** - Environment variable management
- **gunicorn** - Production WSGI server


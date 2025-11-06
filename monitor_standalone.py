#!/usr/bin/env python3
"""
Standalone script to run the monitor without the Flask API
Usage: python monitor_standalone.py
"""

import asyncio
from app.monitor import OpenAIStatusTracker, MultiServiceStatusTracker
import os

async def main():
    """Main function to start the monitoring service"""
    
    # Choose which tracker to use:
    monitor_type = os.getenv('MONITOR_TYPE', 'multi')  # 'openai' or 'multi'
    
    if monitor_type == "openai":
        # Single service - OpenAI only
        tracker = OpenAIStatusTracker()
        await tracker.fetch_initial_incidents()
        print("🚀 Starting OpenAI Status Monitor")
        print("✅ Monitor active - waiting for incidents...\n")
        
        while True:
            alerts = await tracker.check_for_updates()
            for alert in alerts:
                print(alert, end='')
            await asyncio.sleep(30)
    else:
        # Multi-service tracker
        multi_tracker = MultiServiceStatusTracker()
        
        # You can customize which services are enabled via environment variables
        # or directly here:
        # multi_tracker.enable_service('github', False)  # Disable GitHub
        # multi_tracker.enable_service('google_cloud', False)  # Disable Google Cloud
        
        await multi_tracker.monitor_services()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Monitoring stopped by user. Goodbye!")
    except Exception as e:
        print(f"💥 Unexpected error: {e}")


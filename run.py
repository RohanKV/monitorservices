from app import create_app
from app.monitor import OpenAIStatusTracker, MultiServiceStatusTracker
import os
import asyncio
import threading

app = create_app()

# Global tracker instance
tracker = None
monitoring_thread = None

def run_monitor_async():
    """Run the monitor in a separate thread with its own event loop"""
    global tracker
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    try:
        # Choose which tracker to use based on environment variable
        monitor_type = os.getenv('MONITOR_TYPE', 'multi')  # 'openai' or 'multi'
        
        if monitor_type == "openai":
            # Single service - OpenAI only
            async def run_single_tracker():
                tracker_instance = OpenAIStatusTracker()
                await tracker_instance.fetch_initial_incidents()
                print("🚀 OpenAI Status Monitor started in background")
                print("✅ Monitor active - waiting for incidents...\n")
                
                while True:
                    alerts = await tracker_instance.check_for_updates()
                    for alert in alerts:
                        print(alert, end='')
                    await asyncio.sleep(30)
            
            loop.run_until_complete(run_single_tracker())
        else:
            # Multi-service tracker
            async def run_multi_tracker():
                multi_tracker = MultiServiceStatusTracker()
                
                # You can customize which services are enabled:
                # multi_tracker.enable_service('github', False)  # Disable GitHub
                # multi_tracker.enable_service('google_cloud', False)  # Disable Google Cloud
                
                await multi_tracker.monitor_services()
            
            loop.run_until_complete(run_multi_tracker())
            
    except Exception as e:
        print(f"❌ Monitor error: {e}")
    finally:
        loop.close()

def start_background_monitor():
    """Start the monitoring service in a background thread"""
    global monitoring_thread
    monitoring_thread = threading.Thread(target=run_monitor_async, daemon=True)
    monitoring_thread.start()
    print("✅ Background monitoring thread started\n")

if __name__ == '__main__':
    # Start the monitor if enabled
    if os.getenv('ENABLE_MONITOR', 'true').lower() == 'true' and True:
        start_background_monitor()
    
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_ENV', 'development') == 'development'
    app.run(host='0.0.0.0', port=port, debug=debug)


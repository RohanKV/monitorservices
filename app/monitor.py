
import asyncio
import aiohttp
import json
import time
from datetime import datetime
from typing import Dict, Any, Optional, List

'''
This class is the base class for all status trackers.
It contains the common functionality for all status trackers.
It is used to format the alerts and clean the status messages.
It is also used to extract the product name from the incident name.
It is also used to check if the incident has a new update.
It is also used to fetch the initial incidents and store them in the database.
It is also used to check for updates and alert the user if there is an issue.
'''
class BaseStatusTracker:
    """Base class for status trackers with common functionality"""
    
    def format_alert(self, timestamp: str, product: str, status: str) -> str:
        """Format the incident data in the exact required format"""
        return f"[{timestamp}] Product: {product}\nStatus: {status}\n{'-'*50}\n"
    
    def clean_status_message(self, message: str) -> str:
        """Clean and shorten the status message for display"""
        if not message or message == 'No details available':
            return "Service issue reported"
            
        # Remove markdown and extra whitespace
        cleaned = message.replace('**', '').replace('*', '').strip()
        
        # Truncate very long messages but keep meaningful content
        if len(cleaned) > 150:
            sentences = cleaned.split('.')
            if len(sentences) > 1:
                cleaned = sentences[0] + '.'
            else:
                cleaned = cleaned[:147] + '...'
        
        return cleaned

'''
This class is the status tracker for the OpenAI Status Page.
It is used to monitor the status of the OpenAI Status Page and alert the user if there is an issue.
It is also used to fetch the initial incidents and store them in the database.
It is also used to check for updates and alert the user if there is an issue.
It is also used to format the alerts and clean the status messages.
It is also used to extract the product name from the incident name.
'''
class OpenAIStatusTracker(BaseStatusTracker):
    """
    Real-time tracker for OpenAI Status Page updates
    """
    
    def __init__(self):
        self.status_url = "https://status.openai.com/api/v2/incidents.json"
        self.last_incident_id = None
        self.known_incidents = set()
        self.last_update_times = {}
        
    async def fetch_initial_incidents(self):
        """Fetch current active incidents to establish baseline"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(self.status_url) as response:
                    if response.status == 200:
                        data = await response.json()
                        incidents = data.get('incidents', [])
                        
                        for incident in incidents:
                            incident_id = incident.get('id')
                            self.known_incidents.add(incident_id)
                            
                            # Store the latest update time for each incident
                            updates = incident.get('incident_updates', [])
                            if updates:
                                latest_update = updates[0]
                                update_time = latest_update.get('updated_at')
                                self.last_update_times[incident_id] = update_time
                        
                        return True
                    else:
                        print(f"❌ Failed to fetch OpenAI incidents: HTTP {response.status}")
                        return False
        except Exception as e:
            print(f"❌ Error fetching OpenAI incidents: {e}")
            return False
    
    def parse_incident_update(self, incident: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Parse incident data and extract relevant information in required format"""
        try:
            incident_id = incident.get('id')
            name = incident.get('name', 'Unknown Incident')
            status = incident.get('status', 'unknown')
            
            # Get the latest update
            updates = incident.get('incident_updates', [])
            latest_update = updates[0] if updates else {}
            update_time = latest_update.get('updated_at', '')
            update_body = latest_update.get('body', 'No details available')
            
            # Extract product name from incident name
            product = self.extract_product_name(name)
            
            # Clean status message
            status_message = self.clean_status_message(update_body)
            
            return {
                'id': incident_id,
                'product': product,
                'status_message': status_message,
                'update_time': update_time,
                'incident_name': name
            }
        except Exception as e:
            print(f"❌ Error parsing OpenAI incident: {e}")
            return None
    
    def extract_product_name(self, incident_name: str) -> str:
        """Extract and format product name from incident name"""
        # Common product mappings for OpenAI
        product_mappings = {
            'chat': 'OpenAI API - Chat Completions',
            'completion': 'OpenAI API - Completions', 
            'api': 'OpenAI API',
            'gpt': 'OpenAI API - GPT',
            'whisper': 'OpenAI API - Whisper',
            'dall-e': 'OpenAI API - DALL-E',
            'embedding': 'OpenAI API - Embeddings',
            'moderation': 'OpenAI API - Moderation',
            'responses': 'OpenAI API - Responses'
        }
        
        incident_lower = incident_name.lower()
        
        for key, product in product_mappings.items():
            if key in incident_lower:
                return product
        
        # Default fallback
        return f"OpenAI API - {incident_name}"
    
    def has_new_update(self, incident_data: Dict[str, Any]) -> bool:
        """Check if this incident has a new update we haven't seen"""
        incident_id = incident_data['id']
        current_update_time = incident_data['update_time']
        
        # New incident we haven't seen before
        if incident_id not in self.known_incidents:
            self.known_incidents.add(incident_id)
            self.last_update_times[incident_id] = current_update_time
            return True
        
        # Existing incident with new update time
        last_time = self.last_update_times.get(incident_id)
        if last_time != current_update_time:
            self.last_update_times[incident_id] = current_update_time
            return True
            
        return False
    
    async def check_for_updates(self) -> List[str]:
        """Check for new updates and return formatted alerts"""
        alerts = []
        try:
            print(f"🔍 Calling OpenAI API: {self.status_url}")
            async with aiohttp.ClientSession() as session:
                async with session.get(self.status_url) as response:
                    if response.status == 200:
                        data = await response.json()
                        incidents = data.get('incidents', [])
                        
                        for incident in incidents:
                            parsed = self.parse_incident_update(incident)
                            if parsed and self.has_new_update(parsed):
                                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                                alert = self.format_alert(
                                    timestamp, 
                                    parsed['product'], 
                                    parsed['status_message']
                                )
                                alerts.append(alert)
                        
        except Exception as e:
            print(f"❌ Error checking OpenAI updates: {e}")
        
        return alerts

# class AWSStatusTracker(BaseStatusTracker):
#     """Tracker for AWS Status Page"""
    
#     def __init__(self):
#         self.status_url = "https://status.aws.amazon.com/data.json"
#         self.known_incidents = set()
#         self.last_update_times = {}
    
#     def extract_product_name(self, service: str) -> str:
#         """Extract product name for AWS"""
#         return f"AWS - {service}"
    
#     async def check_for_updates(self) -> List[str]:
#         """Check for AWS status updates"""
#         alerts = []
#         try:
#             async with aiohttp.ClientSession() as session:
#                 async with session.get(self.status_url) as response:
#                     if response.status == 200:
#                         data = await response.text()
#                         # AWS returns JSONP, so we need to parse it
#                         if data.startswith('callback('):
#                             data = data[9:-2]  # Remove callback wrapper
                        
#                         status_data = json.loads(data)
#                         current_issues = status_data.get('current', [])
                        
#                         for issue in current_issues:
#                             issue_id = issue.get('id')
#                             service = issue.get('service', 'Unknown Service')
#                             status_message = self.clean_status_message(issue.get('summary', 'Service issue'))
#                             update_time = issue.get('date')
                            
#                             # Check if this is a new update
#                             if issue_id not in self.known_incidents:
#                                 self.known_incidents.add(issue_id)
#                                 self.last_update_times[issue_id] = update_time
                                
#                                 timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
#                                 product = self.extract_product_name(service)
#                                 alert = self.format_alert(timestamp, product, status_message)
#                                 alerts.append(alert)
                            
#         except Exception as e:
#             print(f"❌ Error checking AWS updates: {e}")
        
#         return alerts

'''
This class is the status tracker for the Google Cloud Status Page.
It is used to monitor the status of the Google Cloud Status Page and alert the user if there is an issue.
It is also used to fetch the initial incidents and store them in the database.
It is also used to check for updates and alert the user if there is an issue.
It is also used to format the alerts and clean the status messages.
It is also used to extract the product name from the incident name.
'''
class GoogleCloudStatusTracker(BaseStatusTracker):
    """Tracker for Google Cloud Status Page"""
    
    def __init__(self):
        self.status_url = "https://status.cloud.google.com/incidents.json"
        self.known_incidents = set()
        self.last_update_times = {}
    
    async def fetch_initial_incidents(self):
        """Fetch current incidents to establish baseline without logging"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(self.status_url) as response:
                    if response.status == 200:
                        data = await response.json()
                        
                        for incident in data:
                            incident_id = incident.get('id')
                            self.known_incidents.add(incident_id)
                            update_time = incident.get('modified')
                            self.last_update_times[incident_id] = update_time
                        
                        return True
                    else:
                        print(f"❌ Failed to fetch Google Cloud incidents: HTTP {response.status}")
                        return False
        except Exception as e:
            print(f"❌ Error fetching Google Cloud incidents: {e}")
            return False
    
    def extract_product_name(self, service: str) -> str:
        """Extract product name for Google Cloud"""
        return f"Google Cloud - {service}"
    
    async def check_for_updates(self) -> List[str]:
        """Check for Google Cloud status updates"""
        alerts = []
        try:
            print(f"🔍 Calling Google Cloud API: {self.status_url}")
            async with aiohttp.ClientSession() as session:
                async with session.get(self.status_url) as response:
                    if response.status == 200:
                        data = await response.json()
                        
                        for incident in data:
                            incident_id = incident.get('id')
                            affected_services = incident.get('affected_products', [])
                            service_name = affected_services[0] if affected_services else 'Unknown Service'
                            status_message = self.clean_status_message(
                                incident.get('updates', [{}])[0].get('text', 'Service issue') if incident.get('updates') else 'Service issue'
                            )
                            update_time = incident.get('modified')
                            
                            # Check if this is a new update
                            if incident_id not in self.known_incidents:
                                self.known_incidents.add(incident_id)
                                self.last_update_times[incident_id] = update_time
                                
                                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                                product = self.extract_product_name(service_name)
                                alert = self.format_alert(timestamp, product, status_message)
                                alerts.append(alert)
                            
        except Exception as e:
            print(f"❌ Error checking Google Cloud updates: {e}")
        
        return alerts

'''
This class is the status tracker for the GitHub Status Page.
It is used to monitor the status of the GitHub Status Page and alert the user if there is an issue.
It is also used to fetch the initial incidents and store them in the database.
It is also used to check for updates and alert the user if there is an issue.
It is also used to format the alerts and clean the status messages.
It is also used to extract the product name from the incident name.
'''
class GitHubStatusTracker(BaseStatusTracker):
    """Tracker for GitHub Status Page"""
    
    def __init__(self):
        self.status_url = "https://www.githubstatus.com/api/v2/incidents.json"
        self.known_incidents = set()
        self.last_update_times = {}
    
    async def fetch_initial_incidents(self):
        """Fetch current incidents to establish baseline without logging"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(self.status_url) as response:
                    if response.status == 200:
                        data = await response.json()
                        incidents = data.get('incidents', [])
                        
                        for incident in incidents:
                            incident_id = incident.get('id')
                            self.known_incidents.add(incident_id)
                            update_time = incident.get('updated_at')
                            self.last_update_times[incident_id] = update_time
                        
                        return True
                    else:
                        print(f"❌ Failed to fetch GitHub incidents: HTTP {response.status}")
                        return False
        except Exception as e:
            print(f"❌ Error fetching GitHub incidents: {e}")
            return False
    
    def extract_product_name(self, component: str) -> str:
        """Extract product name for GitHub"""
        return f"GitHub - {component}"
    
    async def check_for_updates(self) -> List[str]:
        """Check for GitHub status updates"""
        alerts = []
        try:
            print(f"🔍 Calling GitHub API: {self.status_url}")
            async with aiohttp.ClientSession() as session:
                async with session.get(self.status_url) as response:
                    if response.status == 200:
                        data = await response.json()
                        incidents = data.get('incidents', [])
                        
                        for incident in incidents:
                            incident_id = incident.get('id')
                            component = incident.get('name', 'GitHub Services')
                            updates = incident.get('incident_updates', [])
                            status_message = self.clean_status_message(
                                updates[0].get('body', 'Service issue') if updates else 'Service issue'
                            )
                            update_time = incident.get('updated_at')
                            
                            # Check if this is a new update
                            if incident_id not in self.known_incidents:
                                self.known_incidents.add(incident_id)
                                self.last_update_times[incident_id] = update_time
                                
                                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                                product = self.extract_product_name(component)
                                alert = self.format_alert(timestamp, product, status_message)
                                alerts.append(alert)
                            
        except Exception as e:
            print(f"❌ Error checking GitHub updates: {e}")
        
        return alerts

'''
This class is the status tracker for the Cloudflare Status Page.
It is used to monitor the status of the Cloudflare Status Page and alert the user if there is an issue.
It is also used to fetch the initial incidents and store them in the database.
It is also used to check for updates and alert the user if there is an issue.
It is also used to format the alerts and clean the status messages.
It is also used to extract the product name from the incident name.
'''
class CloudflareStatusTracker(BaseStatusTracker):
    """Tracker for Cloudflare Status Page"""
    
    def __init__(self):
        self.status_url = "https://www.cloudflarestatus.com/api/v2/incidents.json"
        self.known_incidents = set()
        self.last_update_times = {}

    async def fetch_initial_incidents(self):
        """Fetch current incidents to establish baseline without logging"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(self.status_url) as response:
                    if response.status == 200:
                        data = await response.json()
                        incidents = data.get('incidents', [])
                        
                        for incident in incidents:
                            incident_id = incident.get('id')
                            self.known_incidents.add(incident_id)
                            update_time = incident.get('updated_at')
                            self.last_update_times[incident_id] = update_time
                        
                        return True
                    else:
                        print(f"❌ Failed to fetch Cloudflare incidents: HTTP {response.status}")
                        return False
        except Exception as e:
            print(f"❌ Error fetching Cloudflare incidents: {e}")
            return False

    def extract_product_name(self, component: str) -> str:
        """Extract product name for Cloudflare"""
        return f"Cloudflare - {component}"
    
    async def check_for_updates(self) -> List[str]:
        """Check for Cloudflare status updates"""
        alerts = []
        try:
            print(f"🔍 Calling Cloudflare API: {self.status_url}")
            async with aiohttp.ClientSession() as session:
                async with session.get(self.status_url) as response:
                    if response.status == 200:
                        data = await response.json()
                        incidents = data.get('incidents', [])
                        
                        for incident in incidents:
                            incident_id = incident.get('id')
                            component = incident.get('name', 'Cloudflare Services')
                            updates = incident.get('incident_updates', [])
                            status_message = self.clean_status_message(
                                updates[0].get('body', 'Service issue') if updates else 'Service issue'
                            )
                            update_time = incident.get('updated_at')
                            
                            # Check if this is a new update
                            if incident_id not in self.known_incidents:
                                self.known_incidents.add(incident_id)
                                self.last_update_times[incident_id] = update_time
                                
                                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                                product = self.extract_product_name(component)
                                alert = self.format_alert(timestamp, product, status_message)
                                alerts.append(alert)
                            
        except Exception as e:
            print(f"❌ Error checking Cloudflare updates: {e}")
        
        return alerts

'''
This class is the status tracker for the Multi-Service Status Page.
It is used to monitor the status of the Multi-Service Status Page and alert the user if there is an issue.
It is also used to fetch the initial incidents and store them in the database.
It is also used to check for updates and alert the user if there is an issue.
It is also used to format the alerts and clean the status messages.
It is also used to extract the product name from the incident name.
'''
class MultiServiceStatusTracker:
    """
    Advanced tracker that can monitor multiple status pages efficiently
    """
    
    def __init__(self):
        self.services = {
            'openai': {
                'tracker': OpenAIStatusTracker(),
                'enabled': True,
                'name': 'OpenAI'
            },
            # 'aws': {
            #     'tracker': AWSStatusTracker(),
            #     'enabled': True,
            #     'name': 'AWS'
            # },
            # 'google_cloud': {
            #     'tracker': GoogleCloudStatusTracker(),
            #     'enabled': True,
            #     'name': 'Google Cloud'
            # },
            'github': {
                'tracker': GitHubStatusTracker(),
                'enabled': True,
                'name': 'GitHub'
            },
            'cloudflare': {
                'tracker': CloudflareStatusTracker(),
                'enabled': True,
                'name': 'Cloudflare'
            }
        }
    
    def enable_service(self, service_name: str, enabled: bool = True):
        """Enable or disable a service"""
        if service_name in self.services:
            self.services[service_name]['enabled'] = enabled
    
    def add_service(self, service_name: str, tracker: BaseStatusTracker, enabled: bool = True):
        """Add a new service to monitor"""
        self.services[service_name] = {
            'tracker': tracker,
            'enabled': enabled,
            'name': service_name
        }
    
    async def monitor_services(self):
        """Monitor all enabled services"""
        print("🚀 Starting Multi-Service Status Monitor")
        print("📡 Monitoring services:")
        for service_id, config in self.services.items():
            if config['enabled']:
                print(f"   ✅ {config['name']}")
        
        # Initialize all enabled services (fetch baseline without logging)
        print("\n🔄 Fetching initial baselines (this won't be logged)...")
        for service_id, config in self.services.items():
            if config['enabled']:
                tracker = config['tracker']
                if hasattr(tracker, 'fetch_initial_incidents'):
                    await tracker.fetch_initial_incidents()
                    print(f"   ✓ {config['name']} baseline loaded")
        
        print("\n💡 Updates will appear in format: [timestamp] Product: ...\\nStatus: ...\\n")
        print("✅ Monitor active - waiting for incidents...\n")
        
        while True:
            try:
                # Check each enabled service for updates
                for service_id, config in self.services.items():
                    if config['enabled']:
                        alerts = await config['tracker'].check_for_updates()
                        
                        # Print any new alerts
                        for alert in alerts:
                            print(alert, end='')
                
                # Wait before next check
                print(f"🔄 Waiting 30 seconds before next check")
                await asyncio.sleep(30)  # Check every 30 seconds
                
            except KeyboardInterrupt:
                raise
            except Exception as e:
                print(f"❌ Multi-service monitor error: {e}")
                await asyncio.sleep(60)  # Wait longer on error

# Usage examples
async def main():
    """Main function to start the monitoring service"""
    
    # Choose which monitor to use:
    monitor_type = "openai"  # Change to "openai" for single service
    
    if monitor_type == "openai":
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
        # Use multi-service tracker
        multi_tracker = MultiServiceStatusTracker()
        
        # You can customize which services are enabled:
        # multi_tracker.enable_service('aws', False)  # Disable AWS
        # multi_tracker.enable_service('github', False)  # Disable GitHub
        
        await multi_tracker.monitor_services()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Monitoring stopped by user. Goodbye!")
    except Exception as e:
        print(f"💥 Unexpected error: {e}")
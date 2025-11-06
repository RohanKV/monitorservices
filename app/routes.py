from flask import Blueprint, jsonify, request
import asyncio
import aiohttp

api_bp = Blueprint('api', __name__)

@api_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'message': 'API is running'
    }), 200

@api_bp.route('/status/current', methods=['GET'])
def get_current_status():
    """Get current OpenAI status"""
    try:
        import requests
        response = requests.get('https://status.openai.com/api/v2/incidents.json', timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            incidents = data.get('incidents', [])
            
            # Filter for active incidents only
            active_incidents = [
                inc for inc in incidents 
                if inc.get('status') in ['investigating', 'identified', 'monitoring']
            ]
            
            return jsonify({
                'status': 'success',
                'total_incidents': len(incidents),
                'active_incidents': len(active_incidents),
                'incidents': incidents[:10]  # Return latest 10
            }), 200
        else:
            return jsonify({
                'status': 'error',
                'message': f'Failed to fetch status: HTTP {response.status_code}'
            }), response.status_code
            
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@api_bp.route('/status/summary', methods=['GET'])
def get_status_summary():
    """Get a summary of the current status"""
    try:
        import requests
        response = requests.get('https://status.openai.com/api/v2/summary.json', timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            return jsonify({
                'status': 'success',
                'data': data
            }), 200
        else:
            return jsonify({
                'status': 'error',
                'message': f'Failed to fetch summary: HTTP {response.status_code}'
            }), response.status_code
            
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@api_bp.route('/example', methods=['GET'])
def example():
    """Example endpoint"""
    return jsonify({
        'message': 'This is an example endpoint'
    }), 200

@api_bp.route('/example', methods=['POST'])
def create_example():
    """Example POST endpoint"""
    data = request.get_json()
    return jsonify({
        'message': 'Data received',
        'data': data
    }), 201


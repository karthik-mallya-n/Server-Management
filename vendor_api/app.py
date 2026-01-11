"""
Mocked Vendor API - Simulates external cloud provider API
Port: 8000
"""
from flask import Flask, jsonify
from datetime import datetime, timedelta
import random

app = Flask(__name__)

def generate_mock_servers():
    """Generate mock server data"""
    server_types = ['web', 'database', 'application', 'cache', 'load-balancer']
    regions = ['us-east-1', 'us-west-2', 'eu-west-1', 'eu-central-1', 'ap-south-1']
    tags = ['production', 'staging']
    
    servers = []
    for i in range(1, 21):  # Generate 20 mock servers
        created_date = datetime.now() - timedelta(days=random.randint(30, 365))
        updated_date = created_date + timedelta(days=random.randint(1, 30))
        engaged_upto = datetime.now() + timedelta(days=random.randint(30, 730))
        
        server = {
            "id": f"srv-{i:03d}",
            "name": f"server-{server_types[i % len(server_types)]}-{i:02d}",
            "type": server_types[i % len(server_types)],
            "rack_id": f"rack-{random.randint(1, 10):02d}",
            "rack_name": f"Data Center Rack {random.randint(1, 10)}",
            "region": regions[i % len(regions)],
            "ip_address": f"192.168.{random.randint(1, 255)}.{random.randint(1, 255)}",
            "tag": tags[i % len(tags)],
            "cpu": random.choice([4, 8, 16, 32, 64]),
            "memory": random.choice([8, 16, 32, 64, 128]),
            "storage": random.choice([250, 500, 1000, 2000]),
            "created_date": created_date.isoformat() + "Z",
            "updated_date": updated_date.isoformat() + "Z",
            "engaged_upto": engaged_upto.isoformat() + "Z" if random.random() > 0.2 else None
        }
        servers.append(server)
    
    return servers


@app.route('/external/servers', methods=['GET'])
def get_servers():
    """
    Get all servers from vendor API
    This endpoint is called by Django during synchronization
    """
    try:
        servers = generate_mock_servers()
        return jsonify(servers), 200
    except Exception as e:
        return jsonify({
            "error": "InternalServerError",
        }), 500


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "service": "Vendor API"}), 200


if __name__ == '__main__':
    print("Starting Vendor API on port 8000...")
    print("Endpoint: http://192.168.2.146:8000/external/servers")
    app.run(host='0.0.0.0', port=8000, debug=True)

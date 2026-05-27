from flask import Flask, jsonify, render_template
import random

app = Flask(__name__)

# Mock database for AWS Resources
RESOURCES = {
    "instances": [
        {"id": "i-0a1b2c3d4e5f6g7h8", "name": "Web-Server-Prod-01", "type": "t3.medium", "status": "running", "ip": "54.210.12.89", "uptime": "14d 6h"},
        {"id": "i-0987654321fedcba0", "name": "DB-Sync-Worker", "type": "t3.small", "status": "stopped", "ip": "-", "uptime": "-"},
        {"id": "i-01122334455667788", "name": "ML-Training-Node", "type": "g4dn.xlarge", "status": "running", "ip": "3.95.148.201", "uptime": "2d 18h"},
    ],
    "s3_buckets": [
        {"name": "production-assets-bucket", "region": "us-east-1", "size": "1.2 TB", "files": 458200},
        {"name": "user-backups-archive", "region": "us-west-2", "size": "850 GB", "files": 12050},
    ],
    "rds_instances": [
        {"id": "db-production", "engine": "PostgreSQL 15.4", "class": "db.r6g.large", "status": "available", "endpoint": "db-prod.c123456.us-east-1.rds.amazonaws.com"},
    ]
}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/resources', methods=['GET'])
def get_resources():
    # Dynamically generate metrics
    cpu_util = random.randint(15, 85)
    network_in = round(random.uniform(5.0, 50.0), 1)
    running_instances = sum(1 for inst in RESOURCES["instances"] if inst["status"] == "running")
    
    return jsonify({
        "resources": RESOURCES,
        "metrics": {
            "cpu_utilization": f"{cpu_util}%",
            "network_in": f"{network_in} MB/s",
            "running_count": running_instances,
            "total_count": len(RESOURCES["instances"])
        }
    })

@app.route('/api/resource/<instance_id>/toggle', methods=['POST'])
def toggle_instance(instance_id):
    for inst in RESOURCES["instances"]:
        if inst["id"] == instance_id:
            if inst["status"] == "running":
                inst["status"] = "stopped"
                inst["ip"] = "-"
                inst["uptime"] = "-"
            else:
                inst["status"] = "running"
                inst["ip"] = f"54.{random.randint(100,250)}.{random.randint(1,250)}.{random.randint(1,250)}"
                inst["uptime"] = "0m"
            return jsonify({"success": True, "instance": inst})
            
    return jsonify({"success": False, "error": "Instance not found"}), 404

@app.route('/feature1')
@app.route('/feauter1')
def feature1():
    return render_template('feature1.html')

@app.route('/feature2')
def feature2():
    return render_template('feature2.html')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=19191, debug=True)

from flask import Flask, jsonify, render_template, request, abort
import random
import boto3
from botocore.exceptions import ClientError, NoCredentialsError
import os

app = Flask(__name__)

S3_BUCKET = "ckc101-02"
S3_REGION = os.environ.get("AWS_DEFAULT_REGION", "ap-northeast-1")

def get_s3_client():
    return boto3.client("s3", region_name=S3_REGION)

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

@app.route('/api/s3/download/<path:key>', methods=['GET'])
def s3_download(key):
    """產生可直接下載的 presigned URL，供前端檢視或下載檔案。"""
    try:
        s3 = get_s3_client()
        url = s3.generate_presigned_url(
            'get_object',
            Params={'Bucket': S3_BUCKET, 'Key': key},
            ExpiresIn=3600,  # 1 hour 有效期
        )
        return jsonify({'success': True, 'url': url, 'key': key})
    except NoCredentialsError:
        return jsonify({'success': False, 'error': 'AWS credentials not configured'}), 500
    except ClientError as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/feature1')
@app.route('/feauter1')
def feature1():
    return render_template('feature1.html')

@app.route('/feature2')
def feature2():
    return render_template('feature2.html')

# ── Feature 3: S3 File Manager ───────────────────────────────────────────────

@app.route('/feature3')
def feature3():
    return render_template('feature3.html', bucket=S3_BUCKET)

@app.route('/api/s3/files', methods=['GET'])
def s3_list_files():
    try:
        s3 = get_s3_client()
        response = s3.list_objects_v2(Bucket=S3_BUCKET)
        files = []
        for obj in response.get('Contents', []):
            files.append({
                "key": obj['Key'],
                "size": obj['Size'],
                "last_modified": obj['LastModified'].strftime('%Y-%m-%d %H:%M:%S'),
                "size_display": _format_size(obj['Size'])
            })
        return jsonify({"success": True, "files": files, "bucket": S3_BUCKET})
    except NoCredentialsError:
        return jsonify({"success": False, "error": "AWS credentials not configured"}), 500
    except ClientError as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/s3/upload', methods=['POST'])
def s3_upload():
    if 'file' not in request.files:
        return jsonify({"success": False, "error": "No file provided"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"success": False, "error": "Empty filename"}), 400

    try:
        s3 = get_s3_client()
        s3.upload_fileobj(
            file,
            S3_BUCKET,
            file.filename,
            ExtraArgs={"ContentType": file.content_type or "application/octet-stream"}
        )
        return jsonify({"success": True, "key": file.filename, "bucket": S3_BUCKET})
    except NoCredentialsError:
        return jsonify({"success": False, "error": "AWS credentials not configured"}), 500
    except ClientError as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/s3/delete/<path:key>', methods=['DELETE'])
def s3_delete(key):
    try:
        s3 = get_s3_client()
        s3.delete_object(Bucket=S3_BUCKET, Key=key)
        return jsonify({"success": True, "key": key})
    except NoCredentialsError:
        return jsonify({"success": False, "error": "AWS credentials not configured"}), 500
    except ClientError as e:
        return jsonify({"success": False, "error": str(e)}), 500

def _format_size(size_bytes):
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 ** 2:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 ** 3:
        return f"{size_bytes / 1024**2:.1f} MB"
    else:
        return f"{size_bytes / 1024**3:.2f} GB"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=19191, debug=True)

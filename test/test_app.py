import sys
import os
import json
import pytest

# Append src folder path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))
# Also append parent folder path in case of absolute imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.app import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_index_page(client):
    """Test that the index page returns HTTP 200 and loads page header."""
    response = client.get('/')
    assert response.status_code == 200
    assert b"AWS Control Center" in response.data
    assert b"AetherCloud" in response.data

def test_get_resources(client):
    """Test retrieval of cloud resource metrics and records."""
    response = client.get('/api/resources')
    assert response.status_code == 200
    data = json.loads(response.data)
    
    assert "resources" in data
    assert "metrics" in data
    assert "instances" in data["resources"]
    assert "s3_buckets" in data["resources"]
    assert "rds_instances" in data["resources"]
    assert len(data["resources"]["instances"]) == 3
    
    # Check CPU utilization structure
    assert "%" in data["metrics"]["cpu_utilization"]

def test_toggle_instance(client):
    """Test EC2 status toggling."""
    # Retrieve current status
    response = client.get('/api/resources')
    data = json.loads(response.data)
    test_instance = data["resources"]["instances"][0]
    inst_id = test_instance["id"]
    original_status = test_instance["status"]
    
    # Call toggle API
    toggle_resp = client.post(f'/api/resource/{inst_id}/toggle')
    assert toggle_resp.status_code == 200
    toggle_data = json.loads(toggle_resp.data)
    assert toggle_data["success"] is True
    
    # Assert change in state
    new_status = toggle_data["instance"]["status"]
    assert new_status != original_status
    if original_status == "running":
        assert new_status == "stopped"
        assert toggle_data["instance"]["ip"] == "-"
    else:
        assert new_status == "running"
        assert toggle_data["instance"]["ip"] != "-"
        
def test_toggle_invalid_instance(client):
    """Test toggle API returns 404 error with non-existent id."""
    toggle_resp = client.post('/api/resource/i-nonexistent/toggle')
    assert toggle_resp.status_code == 404
    data = json.loads(toggle_resp.data)
    assert data["success"] is False
    assert "Instance not found" in data["error"]

def test_feature1(client):
    """Test that feature1 endpoint returns HTML containing required header."""
    response = client.get('/feature1')
    assert response.status_code == 200
    assert "台股股市的股價+實時股價" in response.data.decode('utf-8')
    
    response_typo = client.get('/feauter1')
    assert response_typo.status_code == 200
    assert "台股股市的股價+實時股價" in response_typo.data.decode('utf-8')

def test_feature2(client):
    """Test that feature2 endpoint returns HTML containing required header."""
    response = client.get('/feature2')
    assert response.status_code == 200
    assert "要找下午上班的公司清單列表" in response.data.decode('utf-8')


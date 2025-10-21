import pytest
import os
os.environ["DATABASE_URL"] = "sqlite:///:memory:"
from app import create_app
from models import db, User

@pytest.fixture
def app():
    import os
    os.environ["DATABASE_URL"] = "sqlite:///:memory:"
    app = create_app()
    app.config['TESTING'] = True
    with app.app_context():
        db.create_all()
        db.session.add(User(username="testuser", role="user"))
        db.session.commit()
        yield app
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

def test_create_task(client):
    res = client.post('/api/tasks', json={'task_name': 'Test Task', 'user_id': 1})
    assert res.status_code == 201, res.get_data(as_text=True)
    data = res.get_json()
    assert data['task_name'] == 'Test Task'
    assert data['user_id'] == 1

def test_list_tasks(client):
    client.post('/api/tasks', json={'task_name': 'Test Task', 'user_id': 1})
    res = client.get('/api/tasks')
    assert res.status_code == 200
    data = res.get_json()
    assert len(data) == 1
    assert data[0]['task_name'] == 'Test Task'

def test_update_task(client):
    client.post('/api/tasks', json={'task_name': 'Old Name', 'user_id': 1})
    res = client.patch('/api/tasks/1', json={'task_name': 'New Name'})
    assert res.status_code == 200, res.get_data(as_text=True)
    data = res.get_json()
    assert data['task_name'] == 'New Name'

def test_delete_task(client):
    client.post('/api/tasks', json={'task_name': 'To Delete', 'user_id': 1})
    res = client.delete('/api/tasks/1')
    assert res.status_code == 204, res.get_data(as_text=True)
    res = client.get('/api/tasks/1')
    assert res.status_code == 404

from flask import Flask, jsonify, request
from config import Settings
from models import db, User, Task, TaskState, Priority
from repository.user_repository import UserRepository
from repository.task_repository import TaskRepository
from services.user_service import UserService
from services.task_service import TaskService

def create_app():
    app = Flask(__name__)
    app.config.from_object(Settings)
    db.init_app(app)

    def user_service():
        return UserService(UserRepository())

    def task_service():
        return TaskService(TaskRepository(), UserRepository())

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.post("/api/users")
    def api_create_user():
        data = request.get_json(force=True, silent=True) or {}
        username = data.get("username")
        role = data.get("role", "user")
        if not username:
            return jsonify({"error": "username is required"}), 422
        try:
            u = user_service().register(username=username, role=role)
        except ValueError as e:
            return jsonify({"error": str(e)}), 409
        return jsonify({
            "id": u.id, "username": u.username, "role": u.role, "created_at": u.created_at.isoformat()
        }), 201

    @app.get("/api/users")
    def api_list_users():
        users = user_service().list_users()
        return jsonify([{
            "id": u.id, "username": u.username, "role": u.role, "created_at": u.created_at.isoformat()
        } for u in users])

    def task_to_dict(t: Task):
        return {
            "task_id": t.task_id,
            "task_name": t.task_name,
            "user_id": t.user_id,
            "created_at": t.created_at.isoformat(),
            "status": t.status.value,
            "due_date": t.due_date.isoformat() if t.due_date else None,
            "priority": t.priority.value,
        }

    @app.post("/api/tasks")
    def api_create_task():
        data = request.get_json(force=True, silent=True) or {}
        try:
            t = task_service().create(data)
        except LookupError as e:
            return jsonify({"error": str(e)}), 404
        except (ValueError, KeyError) as e:
            return jsonify({"error": str(e)}), 422
        return jsonify(task_to_dict(t)), 201

    @app.get("/api/tasks")
    def api_list_tasks():
        tasks = task_service().list()
        return jsonify([task_to_dict(t) for t in tasks])

    @app.get("/api/tasks/<int:task_id>")
    def api_get_task(task_id: int):
        try:
            t = task_service().get(task_id)
        except LookupError:
            return jsonify({"error": "task not found"}), 404
        return jsonify(task_to_dict(t))

    @app.patch("/api/tasks/<int:task_id>")
    def api_update_task(task_id: int):
        data = request.get_json(force=True, silent=True) or {}
        try:
            t = task_service().update(task_id, data)
        except LookupError:
            return jsonify({"error": "task not found"}), 404
        except (ValueError, KeyError) as e:
            return jsonify({"error": str(e)}), 422
        return jsonify(task_to_dict(t))

    @app.delete("/api/tasks/<int:task_id>")
    def api_delete_task(task_id: int):
        try:
            task_service().delete(task_id)
        except LookupError:
            return jsonify({"error": "task not found"}), 404
        return ("", 204)

    @app.cli.command("db_create")
    def db_create():
        with app.app_context():
            db.create_all()
            print("✅ Tables created")

    return app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)

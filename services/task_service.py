from datetime import datetime, date
from typing import List, Optional, Dict, Any
from models import Task, TaskState, Priority
from repository.task_repository import TaskRepository
from repository.user_repository import UserRepository

class TaskService:
    def __init__(self, tasks: TaskRepository, users: UserRepository):
        self.tasks = tasks
        self.users = users

    def _parse_due_date(self, value: Optional[str]) -> Optional[date]:
        if value in (None, "", "null"):
            return None
        return datetime.strptime(value, "%Y-%m-%d").date()

    def create(self, payload: Dict[str, Any]) -> Task:
        task_name = payload.get("task_name")
        user_id = payload.get("user_id")
        if not task_name or not user_id:
            raise ValueError("task_name and user_id are required")

        user = self.users.get_by_id(int(user_id))
        if not user:
            raise LookupError("user not found")

        status = TaskState(payload.get("status", TaskState.PENDING.value))
        priority = Priority(payload.get("priority", Priority.MEDIUM.value))
        due_date = self._parse_due_date(payload.get("due_date"))

        t = Task(task_name=task_name, user_id=user.id, status=status, priority=priority, due_date=due_date)
        return self.tasks.create(t)

    def list(self) -> List[Task]:
        return self.tasks.list_all()

    def get(self, task_id: int) -> Task:
        t = self.tasks.get_by_id(task_id)
        if not t:
            raise LookupError("task not found")
        return t

    def update(self, task_id: int, payload: Dict[str, Any]) -> Task:
        t = self.get(task_id)

        if "task_name" in payload:
            t.task_name = payload["task_name"]
        if "status" in payload:
            t.status = TaskState(payload["status"])
        if "priority" in payload:
            t.priority = Priority(payload["priority"])
        if "due_date" in payload:
            t.due_date = self._parse_due_date(payload["due_date"])

        return self.tasks.save(t)

    def delete(self, task_id: int) -> None:
        t = self.get(task_id)
        self.tasks.delete(t)

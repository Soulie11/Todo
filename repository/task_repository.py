from typing import Optional, List
from models import db, Task

class TaskRepository:
    def create(self, task: Task) -> Task:
        db.session.add(task)
        db.session.commit()
        return task

    def get_by_id(self, task_id: int) -> Optional[Task]:
        return db.session.get(Task, task_id)

    def list_all(self) -> List[Task]:
        return Task.query.order_by(Task.task_id.asc()).all()

    def delete(self, task: Task) -> None:
        db.session.delete(task)
        db.session.commit()

    def save(self, task: Task) -> Task:
        db.session.commit()
        return task

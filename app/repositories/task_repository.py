from app.models import Task
from app import db

class TaskRepository:
    """Репозиторий для работы с задачами."""
    @staticmethod
    def get_all():
        """Все задачи."""
        return Task.query.all()

    @staticmethod
    def get_by_id(task_id):
        """Задача по ID (или None)."""
        return Task.query.get(task_id)


    @staticmethod
    def update_status(task_id, new_status):
        """Обновить статус задачи и сохранить."""
        task = Task.query.get(task_id)
        if task:
            task.status = new_status
            db.session.commit()
        return task
from app.models import User
from app import db

class UserRepository:
    """Репозиторий для работы с пользователями."""
    @staticmethod
    def get_by_email(email):
        """Пользователь по email (или None)."""
        return User.query.filter_by(email=email).first()

    @staticmethod
    def get_by_id(user_id):
        """Пользователь по ID (или None)."""
        return db.session.get(User, user_id)

    @staticmethod
    def create(user):
        """Добавить пользователя и сохранить."""
        from app import db
        db.session.add(user)
        db.session.commit()
        return user
from typing import Optional, List
from models import db, User

class UserRepository:
    def create(self, username: str, role: str = "user") -> User:
        u = User(username=username, role=role)
        db.session.add(u)
        db.session.commit()
        return u

    def get_by_id(self, user_id: int) -> Optional[User]:
        return db.session.get(User, user_id)

    def get_by_username(self, username: str) -> Optional[User]:
        return User.query.filter_by(username=username).first()

    def list_all(self) -> List[User]:
        return User.query.order_by(User.id.asc()).all()

from typing import List
from models import User
from repository.user_repository import UserRepository

class UserService:
    def __init__(self, users: UserRepository):
        self.users = users

    def register(self, username: str, role: str = "user") -> User:
        if self.users.get_by_username(username):
            raise ValueError("username already exists")
        return self.users.create(username=username, role=role)

    def list_users(self) -> List[User]:
        return self.users.list_all()

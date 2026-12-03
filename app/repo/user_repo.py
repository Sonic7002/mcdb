from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from ..models.user import User

class UserRepo:
    def create(self, db: Session, data: str) -> str | None:
        user = User(name = data)
        token =user.set_token()
        try:
            db.add(user)
            db.commit()
            db.refresh(user)
            return token
        except IntegrityError:
            return None

    def get_by_id(self, db: Session, user_id: UUID) ->  User | None:
        return db.query(User).filter(User.id == str(user_id)).first()

    def get_by_name(self, db: Session, name: str) -> User | None:
        return db.query(User).filter(User.name == name).first()

    def get_all(self, db:Session) -> list[User] :
        return db.query(User).all()
    
    def delete_by_id(self, db: Session, user_id: UUID) -> User | None:
        user = self.get_by_id(db, user_id)
        if user is None:
            return None
        db.delete(user)
        db.commit()
        return user

    def delete_by_name(self, db: Session, name: str) -> User | None:
        user = self.get_by_name(db, name)
        if user is None:
            return None
        db.delete(user)
        db.commit()
        return user

    def save(self, db: Session, user: User) -> User:
        try:
            db.commit()
            db.refresh(user)
            return user
        except IntegrityError:
            raise ValueError("a user with same name already exists")

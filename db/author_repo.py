from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from typing import List, Optional
from db.models import Author



class AuthorRepo:
    def __init__(self, session: Session):
        self.session = session

    def get_author_by_id(self, author_id: int) -> Optional[Author]:
        stmt = select(Author).where(Author.id == author_id)
        result = self.session.execute(stmt).scalars().first()
        if not result:
            raise HTTPException(status_code=404, detail="Author not found")
        return result


    def list_authors(self) -> List[Author]:
        stmt = select(Author)
        result = self.session.execute(stmt).scalars().all()
        return result

    def create_author(self, author: Author ) -> Author:
        self.session.add(author)
        self.session.commit()
        self.session.refresh(author)
        return author

    def update_author(self, author: Author)-> Author:
        self.session.commit()
        self.session.refresh(author)
        return author

    def delete_by_id(self, author_id: int)-> None:
        author = self.get_author_by_id(author_id=author_id)
        self.session.delete(author)
        self.session.commit()


# app/db/models.py
from sqlalchemy import Column, String, Integer, Text, ForeignKey
from sqlalchemy.orm import relationship
from .database import Base

class Document(Base):
    __tablename__ = "documents"

    id = Column(String, primary_key=True)
    filename = Column(String)
    stored_path = Column(String)
    num_pages = Column(Integer)
    text_length = Column(Integer)

    chunks = relationship("Chunk", back_populates="document")


class Chunk(Base):
    __tablename__ = "chunks"

    id = Column(String, primary_key=True)
    document_id = Column(String, ForeignKey("documents.id"))
    page_number = Column(Integer)
    char_start = Column(Integer)
    char_end = Column(Integer)
    text = Column(Text)

    document = relationship("Document", back_populates="chunks")

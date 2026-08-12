from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class Batch(Base):
    __tablename__ = "batch"

    id = Column(Integer, primary_key=True, index=True)
    status = Column(String, default="uploaded")
    progress = Column(Integer, default=0)
    contentType = Column(String, default="eblast")
    errorMessage = Column(Text, nullable=True)
    generatedWebsiteCopy = Column(Text, nullable=True)
    generatedNewsletter = Column(Text, nullable=True)
    generatedSocialMedia = Column(Text, nullable=True)
    eblastContentJson = Column(Text, nullable=True)  # raw AI-generated eblast fields (headline/summary/stats/bullets), kept separate from the rendered HTML so the article URL can be updated without re-generating content
    articleUrl = Column(String, nullable=True)  # manually pasted live blog URL, injected into the eblast CTA at render time
    createdAt = Column(DateTime, default=func.now())
    updatedAt = Column(DateTime, default=func.now(), onupdate=func.now())

    items = relationship("BatchItem", back_populates="batch", cascade="all, delete-orphan")

class BatchItem(Base):
    __tablename__ = "batch_item"

    id = Column(Integer, primary_key=True, index=True)
    batchId = Column(Integer, ForeignKey("batch.id"))
    type = Column(String)
    value = Column(String)
    filename = Column(String, nullable=True)
    order = Column(Integer, default=0)
    status = Column(String, default="pending")
    extractedText = Column(Text, nullable=True)
    createdAt = Column(DateTime, default=func.now())

    batch = relationship("Batch", back_populates="items")

from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class BatchItemBase(BaseModel):
    type: str
    value: str
    filename: Optional[str] = None
    order: int = 0
    status: str = "pending"
    extractedText: Optional[str] = None

class BatchItemCreate(BatchItemBase):
    pass

class BatchItem(BatchItemBase):
    id: int
    batchId: int
    createdAt: datetime

    class Config:
        from_attributes = True

class BatchBase(BaseModel):
    status: str = "uploaded"
    progress: int = 0
    contentType: str = "eblast"

class BatchCreate(BatchBase):
    pass

class Batch(BatchBase):
    id: int
    errorMessage: Optional[str] = None
    generatedWebsiteCopy: Optional[str] = None
    generatedNewsletter: Optional[str] = None
    generatedSocialMedia: Optional[str] = None
    articleUrl: Optional[str] = None
    createdAt: datetime
    updatedAt: datetime
    items: List[BatchItem] = []

    class Config:
        from_attributes = True

class GenerateRequest(BaseModel):
    itemIds: List[int]

class ArticleUrlUpdate(BaseModel):
    articleUrl: str

from pydantic import BaseModel, Field
from typing import List, Optional

class ExtractedPerson(BaseModel):
    name: str = Field(..., description="Full name of the person")
    role: Optional[str] = Field(None, description="Job title or role (e.g. CEO, Board Member)")
    title: Optional[str] = Field(None, description="Specific job title if available (e.g. 'Independent Director', 'EVP of Sales')")
    role_type: Optional[str] = Field(None, description="Category of role: 'Board', 'Executive', 'Advisor', or 'Other'")
    start_date: Optional[str] = Field(None, description="Start date of role in YYYY-MM-DD format if mentioned")
    end_date: Optional[str] = Field(None, description="End date of role in YYYY-MM-DD format if mentioned")
    confidence: float = Field(..., description="Confidence score 0-1")

class ExtractedCompany(BaseModel):
    name: str = Field(..., description="Name of the company")
    confidence: float = Field(..., description="Confidence score 0-1")

class ExtractedTopic(BaseModel):
    label: str = Field(..., description="Short descriptive label for the topic")
    category: Optional[str] = Field(None, description="High-level category (e.g. AI, ESG, Risk)")
    importance: int = Field(..., description="Importance score 1-5")

class ExtractedEvent(BaseModel):
    type: str = Field(..., description="Type of event (e.g. Product_Launch, Partnership, M&A, Leadership_Change, GenAI_Pivot)")
    headline: str = Field(..., description="Short, catchy headline for the event")
    description: str = Field(..., description="Brief summary of the event")
    date: Optional[str] = Field(None, description="Date of the event in YYYY-MM-DD format")

class ExtractionResult(BaseModel):
    people: List[ExtractedPerson] = []
    companies: List[ExtractedCompany] = []
    topics: List[ExtractedTopic] = []
    events: List[ExtractedEvent] = []

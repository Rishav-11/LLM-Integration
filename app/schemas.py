from pydantic import BaseModel


class ChatRequest(BaseModel):
    text: str


class ChatResponse(BaseModel):
    reply: str


class WebsiteRequest(BaseModel):
    description: str
    folder: str | None = None   # empty = new site, given = modify that site


class WebsiteResponse(BaseModel):
    folder: str
    summary: str
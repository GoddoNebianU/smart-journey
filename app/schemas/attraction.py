from pydantic import BaseModel


class AttractionOut(BaseModel):
    id: str
    name: str
    area: str | None = None
    location: str | None = None
    parameters: str | None = None
    core_function: str | None = None
    culture: str | None = None
    description: str | None = None
    highlights: str | None = None
    show_info: str | None = None
    remarks: str | None = None

from pydantic import BaseModel, Field

class GarmentAttributes(BaseModel):
    description: str = Field(default="unknown")
    garment_type: str = Field(default="unknown")
    style: str = Field(default="unknown")
    material: str = Field(default="unknown")
    color_palette: str = Field(default="unknown")
    pattern: str = Field(default="unknown")
    season: str = Field(default="unknown")
    occasion: str = Field(default="unknown")
    consumer_profile: str = Field(default="unknown")
    trend_notes: str = Field(default="unknown")
    continent: str = Field(default="unknown")
    country: str = Field(default="unknown")
    city: str = Field(default="unknown")
    year: str = Field(default="unknown")
    month: str = Field(default="unknown")

    class Config:
        extra = "ignore"   # Ignore unexpected fields from AI response


class AnnotationInput(BaseModel):
    annotation_tags: str = Field(default="")
    annotation_notes: str = Field(default="")
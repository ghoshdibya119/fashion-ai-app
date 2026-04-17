from sqlalchemy import Column, Integer, String, Text, Index
from .database import Base

class GarmentImage(Base):
    __tablename__ = "garment_images"

    id = Column(Integer, primary_key=True, index=True)

    image_path = Column(String, nullable=False)
    designer = Column(String, default="Unknown", index=True)

    description = Column(Text, default="")

    garment_type = Column(String, default="unknown", index=True)
    style = Column(String, default="unknown", index=True)
    material = Column(String, default="unknown", index=True)
    color_palette = Column(String, default="unknown", index=True)
    pattern = Column(String, default="unknown", index=True)
    season = Column(String, default="unknown", index=True)
    occasion = Column(String, default="unknown", index=True)

    consumer_profile = Column(String, default="unknown")

    trend_notes = Column(Text, default="")

    continent = Column(String, default="unknown", index=True)
    country = Column(String, default="unknown", index=True)
    city = Column(String, default="unknown", index=True)

    year = Column(String, default="2026", index=True)
    month = Column(String, default="April", index=True)

    annotation_tags = Column(Text, default="")
    annotation_notes = Column(Text, default="")

# Composite indexes for common filters (performance boost)
Index("idx_location_time", GarmentImage.country, GarmentImage.city, GarmentImage.year, GarmentImage.month)
Index("idx_garment_filters", GarmentImage.garment_type, GarmentImage.style, GarmentImage.occasion)
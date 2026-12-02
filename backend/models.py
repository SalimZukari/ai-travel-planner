from sqlalchemy import Column, Integer, String, Float, Text, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from database import Base
from sqlalchemy import Boolean




class Country(Base):
    __tablename__ = "countries"

    iso2 = Column(String(2), primary_key=True)
    name = Column(String, nullable=False)
    cities_fetched = Column(Boolean, default=False)  # add this

    destinations = relationship("Destination", back_populates="country_ref")



class Destination(Base):
    __tablename__ = "destinations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    iso2 = Column(String(2), ForeignKey("countries.iso2"), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    population = Column(Integer, nullable=True)
    source = Column(String, nullable=False, default="seed")

    __table_args__ = (
        UniqueConstraint("name", "iso2", name="uq_destination_name_iso2"),
    )

    country_ref = relationship("Country", back_populates="destinations")
    trip_links = relationship("TripDestination", back_populates="destination")



class TripRequest(Base):
    __tablename__ = "trip_requests"

    id = Column(Integer, primary_key=True, index=True)
    description = Column(Text, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    destinations = relationship("TripDestination", back_populates="trip")
    itinerary = relationship("Itinerary", back_populates="trip", uselist=False)


class TripDestination(Base):
    __tablename__ = "trip_destinations"

    id = Column(Integer, primary_key=True, index=True)
    trip_request_id = Column(Integer, ForeignKey("trip_requests.id"), nullable=False)
    destination_id = Column(Integer, ForeignKey("destinations.id"), nullable=False)
    order_index = Column(Integer, nullable=False)

    trip = relationship("TripRequest", back_populates="destinations")
    destination = relationship("Destination", back_populates="trip_links")


class Itinerary(Base):
    __tablename__ = "itineraries"

    id = Column(Integer, primary_key=True, index=True)
    trip_request_id = Column(Integer, ForeignKey("trip_requests.id"), nullable=False, unique=True)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    trip = relationship("TripRequest", back_populates="itinerary")

    trip = relationship("TripRequest", back_populates="itinerary")
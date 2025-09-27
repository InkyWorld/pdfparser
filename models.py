from sqlalchemy import Column, ForeignKey, Integer, String
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class Request(Base):
    __tablename__ = "requests"
    id = Column(Integer, primary_key=True, autoincrement=True)
    asvp = Column(String, nullable=False)
    pib = Column(String, nullable=False)

    vehicles = relationship("Vehicle", back_populates="request")


class Vehicle(Base):
    __tablename__ = "vehicles"
    id = Column(Integer, primary_key=True, autoincrement=True)
    request_id = Column(Integer, ForeignKey("requests.id"), nullable=False)
    mark = Column(String, nullable=True)
    model = Column(String, nullable=True)
    category = Column(String, nullable=True)
    year = Column(String, nullable=True)
    license_plate = Column(String, nullable=True)
    raw_result = Column(String, nullable=True)

    request = relationship("Request", back_populates="vehicles")

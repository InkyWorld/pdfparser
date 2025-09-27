import sqlite3

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker, joinedload

from models import Base, Request, Vehicle


class Repository:
    """Database repository using SQLAlchemy ORM for Requests and Vehicles.

    This class provides methods to add requests with their associated vehicles
    and to query stored requests. Foreign key support is enabled for SQLite.
    """

    def __init__(self, db_url="sqlite:///vehicles.db"):
        """Initialize the repository with a database engine and session factory.

        Args:
            db_url (str): SQLAlchemy database URL. Default is SQLite file 'vehicles.db'.
        """
        self.engine = create_engine(db_url, echo=False)

        @event.listens_for(Engine, "connect")
        def _enable_foreign_keys(dbapi_connection, connection_record):
            """Enable SQLite foreign key support on connection."""
            if isinstance(dbapi_connection, sqlite3.Connection):
                cursor = dbapi_connection.cursor()
                cursor.execute("PRAGMA foreign_keys=ON;")
                cursor.close()

        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)

    def add_request(self, data: dict):
        """Add a new Request and its associated Vehicles to the database.

        Args:
            data (dict): Dictionary containing keys:
                - 'asvp': ASVP number
                - 'pib': debtor's full name
                - 'vehicles': list of vehicle dicts, each containing:
                    - mark
                    - model
                    - category
                    - year
                    - license_plate
                    - raw_result
        """
        session = self.Session()
        try:
            req = Request(asvp=data["asvp"], pib=data["pib"])
            session.add(req)
            session.flush()

            for v in data["vehicles"]:
                vehicle = Vehicle(
                    request_id=req.id,
                    mark=v.get("mark"),
                    model=v.get("model"),
                    category=v.get("category"),
                    year=v.get("year"),
                    license_plate=v.get("license_plate"),
                    raw_result=v.get("raw_result"),
                )
                session.add(vehicle)

            session.commit()
        finally:
            session.close()

    def get_all_requests(self):
        """Retrieve all Request records from the database.

        Returns:
            list[Request]: List of Request objects with their attributes.
        """
        session = self.Session()
        try:
            return session.query(Request).options(joinedload(Request.vehicles)).all()
        finally:
            session.close()


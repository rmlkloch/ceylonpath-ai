import sys
import os

# Add the backend directory to sys.path so we can import 'app'
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import engine, Base, SessionLocal
from app.models.location import Location
from app.models.route import RouteSegment

def init_db():
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)

def seed_data():
    db = SessionLocal()
    
    if db.query(Location).first():
        print("Database already contains data. Skipping seed.")
        db.close()
        return

    mock_locations = [
        Location(
            name="Sigiriya Rock Fortress",
            description="Ancient palace and fortress complex.",
            latitude=7.9570,
            longitude=80.7603,
            category="Heritage",
            is_verified=True,
            sensitivity_level="Medium"
        ),
        Location(
            name="Nine Arches Bridge",
            description="Iconic colonial-era railway bridge in Ella.",
            latitude=6.8767,
            longitude=81.0607,
            category="Landmark",
            is_verified=True,
            sensitivity_level="Low"
        ),
        Location(
            name="Secret Waterfall Ella",
            description="A hidden, secluded waterfall deep in the tea plantations.",
            latitude=6.8650,
            longitude=81.0500,
            category="Hidden Gem",
            is_verified=False,
            sensitivity_level="High"
        ),
        Location(
            name="Ancient Forest Ruin Anuradhapura",
            description="Overgrown remnants of a forgotten monastery.",
            latitude=8.3499,
            longitude=80.3899,
            category="Hidden Gem",
            is_verified=False,
            sensitivity_level="High"
        ),
        Location(
            name="Yala National Park Block 1",
            description="Popular safari destination known for leopards.",
            latitude=6.3756,
            longitude=81.5156,
            category="Nature",
            is_verified=True,
            sensitivity_level="High"
        )
    ]

    db.add_all(mock_locations)
    db.commit()
    print(f"Successfully inserted {len(mock_locations)} mock locations into the database.")
    db.close()

if __name__ == "__main__":
    init_db()
    seed_data()

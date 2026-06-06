from .config import Base, engine
from .models.calendly_token_model import CalendlyTokenModel
from .models.google_calendar_token_model import GoogleCalendarTokenModel
from .models.outlook_token_model import OutlookTokenModel


def init_database():
    """Initialize the database by creating all tables"""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")


def test_connection():
    """Test the database connection"""
    try:
        with engine.connect() as connection:
            # Use proper SQLAlchemy text() for SQL statements
            from sqlalchemy import text
            result = connection.execute(text("SELECT 1"))
            print("Database connection test successful!")
            return True
    except Exception as e:
        print(f"Database connection failed: {e}")
        return False


if __name__ == "__main__":
    if test_connection():
        init_database()
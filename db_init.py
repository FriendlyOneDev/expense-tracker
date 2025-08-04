from models import init_db, get_session
from datetime import datetime


def create_test_data(session):
    """Insert test data into the database"""
    print("Creating test data...")

    from models import User, Category, Expense

    # Create users
    user1 = User(username="john_doe", password="secure123", currency="USD")
    user2 = User(username="jane_smith", password="password456", currency="EUR")
    session.add_all([user1, user2])
    session.commit()

    # [Rest of your test data creation code...]
    # Copy the rest of your create_test_data function here

    print("Test data created successfully!")


def main():
    # Initialize database with echo=True to see SQL statements
    engine = init_db(echo=True)

    # Create a session and add test data
    session = get_session(engine)
    try:
        create_test_data(session)
    except Exception as e:
        print(f"Error creating test data: {e}")
        session.rollback()
    finally:
        session.close()


if __name__ == "__main__":
    main()

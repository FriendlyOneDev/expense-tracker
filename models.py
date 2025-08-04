from datetime import datetime
from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    Numeric,
    ForeignKey,
    Index,
)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker
import argparse

Base = declarative_base()


def init_db(engine=None, echo=False):
    """Initialize the database connection and create tables"""
    if engine is None:
        engine = create_engine("sqlite:///expense_tracker.db", echo=echo)
    Base.metadata.create_all(engine)
    return engine


def get_session(engine):
    """Create a new session for database operations"""
    Session = sessionmaker(bind=engine)
    return Session()


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    username = Column(String, nullable=False, unique=True)
    password = Column(String, nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    currency = Column(String, nullable=False, default="USD")

    categories = relationship(
        "Category", back_populates="user", cascade="all, delete-orphan"
    )
    expenses = relationship(
        "Expense", back_populates="user", cascade="all, delete-orphan"
    )

    __table_args__ = (Index("ix_users_username", username, unique=True),)


class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True)
    user_id = Column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    name = Column(String, nullable=False)
    parent_id = Column(Integer, ForeignKey("categories.id", ondelete="RESTRICT"))

    user = relationship("User", back_populates="categories")
    parent = relationship("Category", remote_side=[id])
    expenses = relationship("Expense", back_populates="category")

    __table_args__ = (
        Index("ix_user_category_name_unique", user_id, name, unique=True),
        Index("ix_category_parent_idx", parent_id),
        Index("ix_user_parent_idx", user_id, parent_id),
    )


class Expense(Base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True)
    amount = Column(Numeric(10, 2), nullable=False)
    note = Column(String)
    category_id = Column(
        Integer, ForeignKey("categories.id", ondelete="RESTRICT"), nullable=False
    )
    user_id = Column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    loan = Column(Boolean, default=False)
    cached_day = Column(DateTime, nullable=False)
    cached_month = Column(DateTime, nullable=False)

    user = relationship("User", back_populates="expenses")
    category = relationship("Category", back_populates="expenses")

    __table_args__ = (
        Index("ix_expenses_user_idx", user_id),
        Index("ix_user_monthly_expenses", user_id, cached_month),
        Index("ix_user_daily_expenses", user_id, cached_day),
        Index("ix_user_category_expenses", user_id, category_id),
        Index("ix_user_category_monthly", user_id, category_id, cached_month),
        Index("ix_user_loan_expenses", user_id, loan),
    )


def create_test_data(session):
    """Insert test data into the database"""
    print("Creating test data...")

    # Create users
    user1 = User(username="john_doe", password="secure123", currency="USD")
    user2 = User(username="jane_smith", password="password456", currency="EUR")
    session.add_all([user1, user2])
    session.commit()

    # Create categories for user1
    food = Category(user_id=user1.id, name="Food")
    transportation = Category(user_id=user1.id, name="Transportation")
    groceries = Category(user_id=user1.id, name="Groceries", parent_id=food.id)
    dining = Category(user_id=user1.id, name="Dining Out", parent_id=food.id)

    # Create categories for user2
    entertainment = Category(user_id=user2.id, name="Entertainment")
    travel = Category(user_id=user2.id, name="Travel")

    session.add_all([food, transportation, groceries, dining, entertainment, travel])
    session.commit()

    # Create expenses for user1
    today = datetime.now()
    first_of_month = today.replace(day=1)

    expense1 = Expense(
        amount=25.50,
        note="Lunch with colleagues",
        category_id=dining.id,
        user_id=user1.id,
        cached_day=today,
        cached_month=first_of_month,
    )

    expense2 = Expense(
        amount=120.75,
        note="Monthly groceries",
        category_id=groceries.id,
        user_id=user1.id,
        cached_day=today,
        cached_month=first_of_month,
    )

    # Create expenses for user2
    expense3 = Expense(
        amount=45.00,
        note="Movie tickets",
        category_id=entertainment.id,
        user_id=user2.id,
        loan=True,
        cached_day=today,
        cached_month=first_of_month,
    )

    session.add_all([expense1, expense2, expense3])
    session.commit()

    print("Test data created successfully!")


################# TESTING AREA BELOW #################


def drop_all_tables(engine):
    """Drop all tables in the database"""
    print("Dropping all tables...")
    Base.metadata.drop_all(engine)
    print("All tables dropped.")


def main():
    parser = argparse.ArgumentParser(description="Manage the expense tracker database")
    parser.add_argument(
        "--flush", action="store_true", help="Drop all tables and recreate them"
    )
    args = parser.parse_args()

    engine = create_engine("sqlite:///expense_tracker.db", echo=True)

    if args.flush:
        drop_all_tables(engine)

    Base.metadata.create_all(engine)

    if not args.flush:
        # Only insert test data if not flushing
        Session = sessionmaker(bind=engine)
        session = Session()
        try:
            create_test_data(session)
        except Exception as e:
            print(f"Error creating test data: {e}")
            session.rollback()
        finally:
            session.close()


if __name__ == "__main__":
    main()

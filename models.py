from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    Boolean,
    DateTime,
    Numeric,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship, backref

from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, nullable=False)
    password = Column(String, nullable=False)
    created_at = Column(DateTime, nullable=False)
    currency = Column(String, nullable=False)

    # Relationships
    categories = relationship(
        "Category", back_populates="user", cascade="all, delete-orphan"
    )
    expenses = relationship(
        "Expense", back_populates="user", cascade="all, delete-orphan"
    )


class Category(Base):
    __tablename__ = "categories"
    __table_args__ = (
        UniqueConstraint("user_id", "name", name="user_category_name_unique"),
    )

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    name = Column(String, nullable=False)
    parent_id = Column(
        Integer, ForeignKey("categories.id", ondelete="RESTRICT"), nullable=True
    )

    # Relationships
    user = relationship("User", back_populates="categories")
    parent = relationship(
        "Category",
        remote_side=[id],
        backref=backref("subcategories", cascade="all, delete-orphan"),
    )

    expenses = relationship("Expense", back_populates="category")


class Expense(Base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, index=True)
    amount = Column(Numeric(10, 2), nullable=False)
    note = Column(String, nullable=True)
    category_id = Column(
        Integer, ForeignKey("categories.id", ondelete="RESTRICT"), nullable=False
    )
    user_id = Column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    loan = Column(Boolean, default=False)
    cached_day = Column(DateTime, nullable=False)
    cached_month = Column(DateTime, nullable=False)

    # Relationships
    user = relationship("User", back_populates="expenses")
    category = relationship("Category", back_populates="expenses")

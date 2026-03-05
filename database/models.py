from datetime import date
from sqlalchemy import Boolean, Date, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .db import Base


class Player(Base):
    __tablename__ = "players"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    first_name: Mapped[str] = mapped_column(String, nullable=False)
    last_name: Mapped[str] = mapped_column(String, nullable=False)
    age: Mapped[int] = mapped_column(Integer, nullable=False)
    position: Mapped[str] = mapped_column(String, nullable=False)
    fifa_rating: Mapped[int] = mapped_column(Integer, nullable=False)

    physical_profile: Mapped["PhysicalProfile"] = relationship(
        "PhysicalProfile", back_populates="player", uselist=False, cascade="all, delete-orphan"
    )
    match_appearances: Mapped[list["MatchAppearance"]] = relationship(
        "MatchAppearance", back_populates="player", cascade="all, delete-orphan"
    )
    matches_as_motm: Mapped[list["Match"]] = relationship(
        "Match", back_populates="man_of_the_match"
    )

class PhysicalProfile(Base):
    __tablename__ = "physical_profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    height_cm: Mapped[int] = mapped_column(Integer, nullable=False)
    weight_kg: Mapped[int] = mapped_column(Integer, nullable=False)
    body_fat_pct: Mapped[float] = mapped_column(Float, nullable=False)
    player_id: Mapped[int] = mapped_column(Integer, ForeignKey("players.id", ondelete="CASCADE"), unique=True, nullable=False)

    player: Mapped["Player"] = relationship(
        "Player", back_populates="physical_profile"
    )

class Match(Base):
    __tablename__ = "matches"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    opponent: Mapped[str] = mapped_column(String, nullable=False)
    match_date: Mapped[date] = mapped_column(Date, nullable=False)
    our_goals: Mapped[int] = mapped_column(Integer, nullable=False)
    opponent_goals: Mapped[int] = mapped_column(Integer, nullable=False)
    man_of_the_match_id: Mapped[int] = mapped_column(Integer, ForeignKey("players.id"), nullable=True)

    man_of_the_match: Mapped["Player"] = relationship(
        "Player", back_populates="matches_as_motm"
    )
    match_appearances: Mapped[list["MatchAppearance"]] = relationship(
        "MatchAppearance", back_populates="match"
    )

class MatchAppearance(Base):
    __tablename__ = "match_appearances"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    player_id: Mapped[int] = mapped_column(Integer, ForeignKey("players.id", ondelete="CASCADE"), nullable=False)
    match_id: Mapped[int] = mapped_column(Integer, ForeignKey("matches.id"), nullable=False)
    is_starter: Mapped[bool] = mapped_column(Boolean, nullable=False)
    minutes_played: Mapped[int] = mapped_column(Integer, nullable=False)
    goals: Mapped[int] = mapped_column(Integer, nullable=False)
    assists: Mapped[int] = mapped_column(Integer, nullable=False)
    yellow_cards: Mapped[int] = mapped_column(Integer, nullable=False)
    red_cards: Mapped[int] = mapped_column(Integer, nullable=False)

    player: Mapped["Player"] = relationship(
        "Player", back_populates="match_appearances"
    )
    match: Mapped["Match"] = relationship(
        "Match", back_populates="match_appearances"
    )

from sqlalchemy import select, func
from .db import get_session
from .models import Match, Player, MatchAppearance, PhysicalProfile


def get_player_full_profile(player_id):
    if player_id <= 0:
        raise ValueError("Player ID must be a positive integer.")

    with get_session() as session:
        stmt = (
            select(Player, PhysicalProfile)
            .outerjoin(PhysicalProfile, Player.id == PhysicalProfile.player_id)
            .where(Player.id == player_id)
        )
        result = session.execute(stmt).one_or_none()
        if result is None:
            return None
        player, profile = result
        return {
            "id": player.id,
            "first_name": player.first_name,
            "last_name": player.last_name,
            "age": player.age,
            "position": player.position,
            "fifa_rating": player.fifa_rating,
            "height_cm": profile.height_cm if profile else None,
            "weight_kg": profile.weight_kg if profile else None,
            "body_fat_pct": profile.body_fat_pct if profile else None,
        }

def get_match_roster(match_id):
    if match_id <= 0:
        raise ValueError("Match ID must be a positive integer.")

    with get_session() as session:
        stmt = (
            select(Player, MatchAppearance, Match)
            .join(MatchAppearance, Player.id == MatchAppearance.player_id)
            .join(Match, Match.id == MatchAppearance.match_id)
            .where(MatchAppearance.match_id == match_id)
        )
        results = session.execute(stmt).all()
        return [
            {
                "player_id": player.id,
                "opponent": match.opponent,
                "match_date": match.match_date,
                "first_name": player.first_name,
                "last_name": player.last_name,
                "position": player.position,
                "is_starter": appearance.is_starter,
                "minutes_played": appearance.minutes_played,
                "goals": appearance.goals,
                "assists": appearance.assists,
                "yellow_cards": appearance.yellow_cards,
                "red_cards": appearance.red_cards,
            }
            for player, appearance, match in results
        ]

def get_season_statistics():
    with get_session() as session:
        stmt = (
            select(
                Player.id,
                Player.first_name,
                Player.last_name,
                Player.position,
                func.coalesce(func.sum(MatchAppearance.goals), 0).label("total_goals"),
                func.coalesce(func.sum(MatchAppearance.assists), 0).label("total_assists"),
                func.coalesce(func.sum(MatchAppearance.yellow_cards), 0).label("total_yellow_cards"),
                func.coalesce(func.sum(MatchAppearance.red_cards), 0).label("total_red_cards"),
                func.coalesce(func.sum(MatchAppearance.minutes_played), 0).label("total_minutes"),
            )
            .outerjoin(MatchAppearance, Player.id == MatchAppearance.player_id)
            .group_by(Player.id)
            .order_by(func.coalesce(func.sum(MatchAppearance.goals), 0).desc()))
        
        results = session.execute(stmt).all()
        return [
            {
                "player_id": row.id,
                "first_name": row.first_name,
                "last_name": row.last_name,
                "position": row.position,
                "total_goals": row.total_goals,
                "total_assists": row.total_assists,
                "total_yellow_cards": row.total_yellow_cards,
                "total_red_cards": row.total_red_cards,
                "total_minutes": row.total_minutes,
            }
            for row in results
        ]

def get_top_rated_players(min_rating, limit):
    if min_rating < 1 or min_rating > 100:
        raise ValueError("Minimum rating must be between 1 and 100.")
    if limit < 1:
        raise ValueError("Limit must be at least 1.")

    with get_session() as session:
        stmt = (
            select(Player)
            .where(Player.fifa_rating >= min_rating)
            .order_by(Player.fifa_rating.desc())
            .limit(limit)
        )
        results = session.execute(stmt).scalars().all()
        return [
            {
                "id": p.id,
                "first_name": p.first_name,
                "last_name": p.last_name,
                "position": p.position,
                "fifa_rating": p.fifa_rating,
            }
            for p in results
        ]

def count_players_by_position():
    with get_session() as session:
        stmt = (
            select(
                Player.position,
                func.count(Player.id).label("player_count"),
            )
            .group_by(Player.position)
            .order_by(func.count(Player.id).desc())
        )
        results = session.execute(stmt).all()
        return [
            {
                "position": row.position,
                "player_count": row.player_count,
            }
            for row in results
        ]

def get_all_matches():
    with get_session() as session:
        stmt = select(Match).order_by(Match.match_date.desc())
        results = session.execute(stmt).scalars().all()
        return [
            {
                "id": m.id,
                "opponent": m.opponent,
                "match_date": m.match_date,
                "our_goals": m.our_goals,
                "opponent_goals": m.opponent_goals,
            }
            for m in results
        ]
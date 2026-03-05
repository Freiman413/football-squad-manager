from datetime import date
from sqlalchemy import select, func
from .db import get_session
from .models import Match, MatchAppearance, PhysicalProfile, Player


def _validate_player_fields(first_name, last_name, age, position, fifa_rating):
    if not first_name or not first_name.strip():
        raise ValueError("First name cannot be empty.")
    if not last_name or not last_name.strip():
        raise ValueError("Last name cannot be empty.")
    if not position or not position.strip():
        raise ValueError("Position cannot be empty.")
    if age < 18 or age > 50:
        raise ValueError("Age must be between 18 and 50.")
    if fifa_rating < 1 or fifa_rating > 100:
        raise ValueError("FIFA rating must be between 1 and 100.")

def update_valid(player_id, first_name=None, last_name=None, age=None, position=None, fifa_rating=None, height_cm=None, weight_kg=None, body_fat_pct=None):
    if player_id <= 0:
        raise ValueError("Player ID must be a positive integer.")
    

    if age is not None and (age < 18 or age > 50):
        raise ValueError("Age must be between 18 and 50.")
    if fifa_rating is not None and (fifa_rating < 1 or fifa_rating > 100):
        raise ValueError("FIFA rating must be between 1 and 100.")
        
    if height_cm is not None and (height_cm < 100 or height_cm > 250):
        raise ValueError("height_cm must be between 100 and 250.")
    if weight_kg is not None and (weight_kg < 40 or weight_kg > 200):
        raise ValueError("weight_kg must be between 40 and 200.")
    if body_fat_pct is not None and (body_fat_pct < 1.0 or body_fat_pct > 60.0):
        raise ValueError("body_fat_pct must be between 1.0 and 60.0.")

def _validate_appearance_fields(minutes_played, red_cards):
    if minutes_played < 0 or minutes_played > 90:
        raise ValueError("minutes_played must be between 0 and 90.")
    if red_cards > 1:
        raise ValueError("A player cannot receive more than 1 red card per match.")
    
def valid_physical_profile(player_id, height_cm, weight_kg, body_fat_pct):
    if player_id <= 0:
        raise ValueError("Player ID must be a positive integer.")
    if height_cm < 100 or height_cm > 250:
        raise ValueError("height_cm must be between 100 and 250.")
    if weight_kg < 40 or weight_kg > 200:
        raise ValueError("weight_kg must be between 40 and 200.")
    if body_fat_pct < 1.0 or body_fat_pct > 60.0:
        raise ValueError("body_fat_pct must be between 1.0 and 60.0.")

def _check_starter_limit(session, match_id):
    count = session.execute(
        select(func.count(MatchAppearance.id)).where(MatchAppearance.match_id == match_id, MatchAppearance.is_starter == True,)).scalar_one()
    if count >= 11:
        raise ValueError("A team cannot have more than 11 starting players.")

def _check_duplicate_appearance(session, player_id, match_id):
    exists = session.execute(
        select(MatchAppearance.id).where(
            MatchAppearance.player_id == player_id,
            MatchAppearance.match_id == match_id,
        )
    ).scalar_one_or_none()
    if exists is not None:
        raise ValueError(
            f"Player {player_id} already has a MatchAppearance for match {match_id}."
        )

def create_player(first_name, last_name, age, position, fifa_rating):
    _validate_player_fields(first_name, last_name, age, position, fifa_rating)

    with get_session() as session:
        player = Player(
            first_name=first_name.strip(),
            last_name=last_name.strip(),
            age=age,
            position=position.strip(),
            fifa_rating=fifa_rating,
        )
        session.add(player)
        session.flush()
        return {
            "id": player.id,
            "first_name": player.first_name,
            "last_name": player.last_name,
            "age": player.age,
            "position": player.position,
            "fifa_rating": player.fifa_rating,
        }

def get_all_players():
    with get_session() as session:
        players = session.execute(select(Player)).scalars().all()
        return [
            {
                "id": p.id,
                "first_name": p.first_name,
                "last_name": p.last_name,
                "age": p.age,
                "position": p.position,
                "fifa_rating": p.fifa_rating,
            }
            for p in players
        ]

def get_player_by_id(player_id):
    if player_id <= 0:
        raise ValueError("Player ID must be a positive integer.")

    with get_session() as session:
        player = session.execute(
            select(Player).where(Player.id == player_id)
        ).scalar_one_or_none()

        if player is None:
            return None

        return {
            "id": player.id,
            "first_name": player.first_name,
            "last_name": player.last_name,
            "age": player.age,
            "position": player.position,
            "fifa_rating": player.fifa_rating,
        }

def update_player_details(player_id, first_name=None, last_name=None, age=None, position=None, fifa_rating=None, height_cm=None, weight_kg=None, body_fat_pct=None):
    update_valid(player_id, first_name, last_name, age, position, fifa_rating, height_cm, weight_kg, body_fat_pct)

    with get_session() as session:
        player = session.execute(
            select(Player).where(Player.id == player_id)
        ).scalar_one_or_none()
        if player is None:
            return None

        if first_name is not None and first_name.strip():
            player.first_name = first_name.strip()
        if last_name is not None and last_name.strip():
            player.last_name = last_name.strip()
        if position is not None and position.strip():
            player.position = position.strip()
        if age is not None:
            player.age = age
        if fifa_rating is not None:
            player.fifa_rating = fifa_rating

        if any(v is not None for v in [height_cm, weight_kg, body_fat_pct]):
            profile = player.physical_profile
            
            if profile is not None:
                if height_cm is not None:
                    profile.height_cm = height_cm
                if weight_kg is not None:
                    profile.weight_kg = weight_kg
                if body_fat_pct is not None:
                    profile.body_fat_pct = body_fat_pct
            else:
                if height_cm is not None and weight_kg is not None and body_fat_pct is not None:
                    player.physical_profile = PhysicalProfile(
                        player_id=player_id,
                        height_cm=height_cm,
                        weight_kg=weight_kg,
                        body_fat_pct=body_fat_pct
                    )
                else:
                    raise ValueError("Cannot update partial physical data. The player lacks a physical profile. " "Provide height, weight, and body fat percentage to create a new one.")

        session.flush()

        return {
            "id": player.id,
            "first_name": player.first_name,
            "last_name": player.last_name,
            "age": player.age,
            "position": player.position,
            "fifa_rating": player.fifa_rating,
            "height_cm": player.physical_profile.height_cm if player.physical_profile else None,
            "weight_kg": player.physical_profile.weight_kg if player.physical_profile else None,
            "body_fat_pct": player.physical_profile.body_fat_pct if player.physical_profile else None,
        }

def delete_player(player_id):
    if player_id is None:
        raise ValueError("Player ID must be provided")

    with get_session() as session:
        player = session.execute(
            select(Player).where(Player.id == player_id)).scalar_one_or_none()
        if player is None:
            return False
        
        motm_matches = session.execute(
            select(Match).where(Match.man_of_the_match_id == player_id)).scalars().all()
        for match in motm_matches:
            match.man_of_the_match_id = None

        session.delete(player)
        return True

def create_match_appearance(
    player_id,
    match_id,
    is_starter,
    minutes_played,
    goals,
    assists,
    yellow_cards,
    red_cards,
):
    if goals < 0 or assists < 0 or yellow_cards < 0 or red_cards < 0:
        raise ValueError("Statistical values cannot be negative.")

    _validate_appearance_fields(minutes_played, red_cards)
    
    with get_session() as session:
        match = session.execute(
            select(Match).where(Match.id == match_id)
        ).scalar_one_or_none()
        
        if match is None:
            raise ValueError(f"Match {match_id} does not exist.")

        current_goals = session.execute(
            select(func.coalesce(func.sum(MatchAppearance.goals), 0))
            .where(MatchAppearance.match_id == match_id)
        ).scalar_one()

        if current_goals + goals > match.our_goals:
            raise ValueError(
                f"Cannot add {goals} goals. It exceeds the match total of {match.our_goals}."
            )

        player = session.execute(
            select(Player).where(Player.id == player_id)
        ).scalar_one_or_none()
        
        if player is None:
            raise ValueError(f"Player {player_id} does not exist.")

        _check_duplicate_appearance(session, player_id, match_id)

        if is_starter:
            _check_starter_limit(session, match_id)

        appearance = MatchAppearance(
            player_id=player_id,
            match_id=match_id,
            is_starter=is_starter,
            minutes_played=minutes_played,
            goals=goals,
            assists=assists,
            yellow_cards=yellow_cards,
            red_cards=red_cards,
        )
        session.add(appearance)
        session.flush()

        return {
            "id": appearance.id,
            "player_id": appearance.player_id,
            "match_id": appearance.match_id,
            "is_starter": appearance.is_starter,
            "minutes_played": appearance.minutes_played,
            "goals": appearance.goals,
            "assists": appearance.assists,
            "yellow_cards": appearance.yellow_cards,
            "red_cards": appearance.red_cards,
        }

def create_match(opponent, match_date, our_goals, opponent_goals, man_of_the_match_id=None):
    if not opponent or not opponent.strip():
        raise ValueError("Opponent name cannot be empty.")
    if not isinstance(match_date, date):
        raise ValueError("match_date must be a datetime.date object.")
    if our_goals < 0 or opponent_goals < 0:
        raise ValueError("Goals cannot be negative.")

    with get_session() as session:
        if man_of_the_match_id is not None:
            player = session.execute(
                select(Player).where(Player.id == man_of_the_match_id)
            ).scalar_one_or_none()
            if player is None:
                raise ValueError(f"Player {man_of_the_match_id} does not exist.")

        match = Match(
            opponent=opponent.strip(),
            match_date=match_date,
            our_goals=our_goals,
            opponent_goals=opponent_goals,
            man_of_the_match_id=man_of_the_match_id,
        )
        session.add(match)
        session.flush()

        return {
            "id": match.id,
            "opponent": match.opponent,
            "match_date": match.match_date,
            "our_goals": match.our_goals,
            "opponent_goals": match.opponent_goals,
            "man_of_the_match_id": match.man_of_the_match_id,
        }

def create_physical_profile(player_id, height_cm, weight_kg, body_fat_pct):
    valid_physical_profile(player_id, height_cm, weight_kg, body_fat_pct)

    with get_session() as session:
        player = session.execute(
            select(Player).where(Player.id == player_id)
        ).scalar_one_or_none()
        if player is None:
            raise ValueError(f"Player {player_id} does not exist.")

        existing = session.execute(
            select(PhysicalProfile).where(PhysicalProfile.player_id == player_id)
        ).scalar_one_or_none()
        if existing is not None:
            raise ValueError(f"Player {player_id} already has a PhysicalProfile.")

        profile = PhysicalProfile(
            player_id=player_id,
            height_cm=height_cm,
            weight_kg=weight_kg,
            body_fat_pct=body_fat_pct,
        )
        session.add(profile)
        session.flush()

        return {
            "id": profile.id,
            "player_id": profile.player_id,
            "height_cm": profile.height_cm,
            "weight_kg": profile.weight_kg,
            "body_fat_pct": profile.body_fat_pct,
        }

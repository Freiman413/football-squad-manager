from datetime import date
from fastapi import APIRouter, HTTPException, Form
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, Field
from typing import Optional
from database import crud
from database import query

router = APIRouter(prefix="/match", tags=["Match"])

class MatchCreate(BaseModel):
    opponent: str
    match_date: date
    our_goals: int = Field(ge=0)
    opponent_goals: int = Field(ge=0)
    man_of_the_match_id: Optional[int] = None

class AppearanceCreate(BaseModel):
    player_id: int
    is_starter: bool
    minutes_played: int = Field(ge=0, le=90)
    goals: int = Field(ge=0)
    assists: int = Field(ge=0)
    yellow_cards: int = Field(ge=0)
    red_cards: int = Field(ge=0, le=1)

@router.get("/{match_id}/roster")
def match_roster(match_id: int):
    try:
        return query.get_match_roster(match_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/", status_code=201)
def create_match(body: MatchCreate):
    try:
        return crud.create_match(
            body.opponent,
            body.match_date,
            body.our_goals,
            body.opponent_goals,
            body.man_of_the_match_id,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{match_id}/appearances", status_code=201)
def add_appearance(match_id: int, body: AppearanceCreate):
    try:
        return crud.create_match_appearance(
            body.player_id,
            match_id,
            body.is_starter,
            body.minutes_played,
            body.goals,
            body.assists,
            body.yellow_cards,
            body.red_cards,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/create")
def match_create(
    opponent: str = Form(...),
    match_date: str = Form(...),      
    our_goals: int = Form(...),
    opponent_goals: int = Form(...),
    man_of_the_match_id: Optional[int] = Form(None),
):
    try:
        parsed_date = date.fromisoformat(match_date)
        crud.create_match(
            opponent,
            parsed_date,
            our_goals,
            opponent_goals,
            man_of_the_match_id,
        )
        return RedirectResponse(
            "/?success=Fixture+added+successfully#manage", status_code=303
        )
    except ValueError as e:
        return RedirectResponse(f"/?error={e}#manage", status_code=303)
    except Exception as e:
        return RedirectResponse(f"/?error=Unexpected+error%3A+{e}#manage", status_code=303)

@router.post("/appearance")
def match_appearance(
    player_id: int = Form(...),
    match_id: int = Form(...),
    is_starter: str = Form("false"),
    minutes_played: int = Form(...),
    goals: int = Form(0),
    assists: int = Form(0),
    yellow_cards: int = Form(0),
    red_cards: int = Form(0),
):
    try:
        starter: bool = is_starter.strip().lower() == "true"
        crud.create_match_appearance(
            player_id,
            match_id,
            starter,
            minutes_played,
            goals,
            assists,
            yellow_cards,
            red_cards,
        )
        return RedirectResponse(
            "/?success=Appearance+logged+successfully#manage", status_code=303
        )
    except ValueError as e:
        return RedirectResponse(f"/?error={e}#manage", status_code=303)
    except Exception as e:
        return RedirectResponse(f"/?error=Unexpected+error%3A+{e}#manage", status_code=303)
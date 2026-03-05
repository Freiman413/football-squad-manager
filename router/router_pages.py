from typing import Optional
from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates
from database import crud, query

router = APIRouter()
templates = Jinja2Templates(directory="templates")

@router.get("/")
def index(
    request: Request,
    match_id: Optional[str] = None,
    min_rating: Optional[str] = "40",
    limit: Optional[str] = "50",
    player_id: Optional[str] = None,
    success: Optional[str] = None,
    error: Optional[str] = None,
):
    safe_match_id = int(match_id) if match_id and match_id.strip() else None
    safe_player_id = int(player_id) if player_id and player_id.strip() else None
    safe_min_rating = int(min_rating) if min_rating and min_rating.strip() else 40
    safe_limit = int(limit) if limit and limit.strip() else 50

    ctx = {
        "request": request,
        "players": [],
        "matches": [],
        "stats": [],
        "positions": [],
        "max_count": 1,
        "top": [],
        "starters": [],
        "subs": [],
        "player": None,
        "match_id": safe_match_id,
        "min_rating": safe_min_rating,
        "limit": safe_limit,
        "player_id": safe_player_id,
        "success": success,
        "error": error,
    }

    try:
        ctx["players"] = crud.get_all_players()
    except Exception:
        pass

    try:
        ctx["matches"] = query.get_all_matches()
    except Exception:
        pass

    try:
        ctx["stats"] = query.get_season_statistics()
    except Exception:
        pass

    try:
        ctx["top"] = query.get_top_rated_players(safe_min_rating, safe_limit)
    except Exception:
        pass

    try:
        positions = query.count_players_by_position()
        ctx["positions"] = positions
        if positions:
            ctx["max_count"] = max(p["player_count"] for p in positions)
    except Exception:
        pass

    if safe_match_id:
        try:
            roster = query.get_match_roster(safe_match_id)
            ctx["starters"] = [p for p in roster if p["is_starter"]]
            ctx["subs"] = [p for p in roster if not p["is_starter"]]
        except Exception:
            pass

    if safe_player_id:
        try:
            ctx["player"] = query.get_player_full_profile(safe_player_id)
        except Exception:
            pass

    return templates.TemplateResponse("index.html", ctx)
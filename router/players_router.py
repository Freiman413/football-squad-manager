from fastapi import APIRouter, HTTPException, Form
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, Field
from typing import Optional
from database import crud
from database import query

router = APIRouter(prefix="/player", tags=["Player"])

class PlayerCreate(BaseModel):
    first_name: str
    last_name: str
    age: int = Field(ge=18, le=50)
    position: str
    fifa_rating: int = Field(ge=1, le=100)

class PlayerUpdate(BaseModel):
    age: int = Field(ge=18, le=50)
    fifa_rating: int = Field(ge=1, le=100)

class PhysicalProfileCreate(BaseModel):
    height_cm: int = Field(ge=100, le=250)
    weight_kg: int = Field(ge=40, le=200)
    body_fat_pct: float = Field(ge=1.0, le=60.0)

@router.get("/")
def list_players():
    try:
        return crud.get_all_players()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/stats")
def season_statistics():
    try:
        return query.get_season_statistics()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/top")
def top_rated(min_rating: int = 50, limit: int = 40):
    try:
        return query.get_top_rated_players(min_rating, limit)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/by-position")
def players_by_position():
    try:
        return query.count_players_by_position()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{player_id}")
def get_player(player_id: int):
    try:
        player = query.get_player_full_profile(player_id)
        if player is None:
            raise HTTPException(status_code=404, detail="Player not found.")
        return player
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/", status_code=201)
def create_player(body: PlayerCreate):
    try:
        return crud.create_player(
            body.first_name, body.last_name, body.age, body.position, body.fifa_rating
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/{player_id}")
def update_player(player_id: int, body: PlayerUpdate):
    try:
        player = crud.update_player_details(player_id=player_id, age=body.age,fifa_rating=body.fifa_rating)
        if player is None:
            raise HTTPException(status_code=404, detail="Player not found.")
        return player
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/{player_id}", status_code=204)
def delete_player(player_id: int):
    try:
        deleted = crud.delete_player(player_id)
        if not deleted:
            raise HTTPException(status_code=404, detail="Player not found.")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{player_id}/profile", status_code=201)
def create_physical_profile(player_id: int, body: PhysicalProfileCreate):
    try:
        return crud.create_physical_profile(
            player_id, body.height_cm, body.weight_kg, body.body_fat_pct
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/create")
def player_create_ui(
    first_name: str = Form(...),
    last_name: str = Form(...),
    age: int = Form(...),
    position: str = Form(...),
    fifa_rating: int = Form(...),
):
    try:
        crud.create_player(first_name, last_name, age, position, fifa_rating)
        return RedirectResponse(
            "/?success=Player+registered+successfully#manage", status_code=303
        )
    except ValueError as e:
        return RedirectResponse(f"/?error={e}#manage", status_code=303)
    except Exception as e:
        return RedirectResponse(f"/?error=Unexpected+error%3A+{e}#manage", status_code=303)

@router.post("/update")
def update_player(
    player_id: int = Form(...),
    age: Optional[int] = Form(None),
    fifa_rating: Optional[int] = Form(None),
    position: Optional[str] = Form(None),
    height_cm: Optional[float] = Form(None),
    weight_kg: Optional[float] = Form(None),
    body_fat_pct: Optional[float] = Form(None)
):
    try:
        success = crud.update_player_details(
            player_id=player_id,
            age=age,
            fifa_rating=fifa_rating,
            position=position if position else None,
            height_cm=height_cm,
            weight_kg=weight_kg,
            body_fat_pct=body_fat_pct
        )
        if success:
            return RedirectResponse(url="/?success=Player+Updated#manage", status_code=303)
        return RedirectResponse(url="/?error=Update+Failed#manage", status_code=303)
    except ValueError as e:
        return RedirectResponse(url=f"/?error={e}#manage", status_code=303)
    except Exception as e:
        return RedirectResponse(url=f"/?error=Unexpected+error%3A+{e}#manage", status_code=303)

@router.post("/delete")
def player_delete_ui(player_id: int = Form(...)):
    try:
        deleted = crud.delete_player(player_id)
        if not deleted:
            return RedirectResponse(
                "/?error=Player+not+found#manage", status_code=303
            )
        return RedirectResponse(
            "/?success=Player+released+from+squad#manage", status_code=303
        )
    except ValueError as e:
        return RedirectResponse(f"/?error={e}#manage", status_code=303)
    except Exception as e:
        return RedirectResponse(f"/?error=Unexpected+error%3A+{e}#manage", status_code=303)
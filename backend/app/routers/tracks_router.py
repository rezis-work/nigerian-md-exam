from fastapi import APIRouter, HTTPException
from app.taxonomy import TRACKS, get_all_tracks

router = APIRouter(prefix="/api/tracks", tags=["tracks"])


@router.get("")
def list_tracks():
    return {"tracks": get_all_tracks()}


@router.get("/{track_id}")
def get_track_detail(track_id: str):
    if track_id not in TRACKS:
        raise HTTPException(status_code=404, detail="Exam track not found")
    return TRACKS[track_id]

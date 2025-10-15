from __future__ import annotations

import csv
import io
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from src.cleaning_robot.config.dependencies import SessionDep
from src.cleaning_robot.database.crud.cleaning_session import cleaning_sessions

router = APIRouter()


@router.get("/history")
def history_csv(db: SessionDep):
    rows = cleaning_sessions.list(db, limit=100_000)
    if not rows:
        raise HTTPException(status_code=404, detail="No cleaning sessions found.")

    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(
        [
            "id",
            "start_time",
            "final_state",
            "num_actions",
            "num_cleaned_tiles",
            "duration",
        ]
    )
    for s in rows:
        w.writerow(
            [
                s.id,
                s.start_time,
                s.final_state,
                s.num_actions,
                s.num_cleaned_tiles,
                s.duration,
            ]
        )
    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="history.csv"'},
    )

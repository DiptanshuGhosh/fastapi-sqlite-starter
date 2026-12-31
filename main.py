import os
import secrets
from contextlib import asynccontextmanager
from typing import Literal
from uuid import UUID

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

import db

STAFF_PIN = os.getenv("STAFF_PIN")


@asynccontextmanager
async def lifespan(app):
    db.init_db()
    yield


app = FastAPI(title="RelayMesh", lifespan=lifespan)


class Report(BaseModel):
    id: UUID  # made by the client, reused on retry
    kind: Literal["sos", "medical", "supplies"]
    severity: int = Field(ge=1, le=3)  # 3 = most urgent
    people: int = Field(ge=1, le=1000)
    landmark: str = Field(min_length=3, max_length=200)


class StatusUpdate(BaseModel):
    status: Literal["new", "acknowledged", "assigned", "resolved"]


def staff(x_staff_pin: str = Header("")):
    if not STAFF_PIN or not secrets.compare_digest(x_staff_pin.encode(), STAFF_PIN.encode()):
        raise HTTPException(401, "Invalid staff PIN")


@app.post("/reports", status_code=201)
def create_report(r: Report):
    return {"code": db.add_report(str(r.id), r.kind, r.severity, r.people, r.landmark)}


@app.get("/reports/{code}")
def track(code: str):
    result = db.get_status(code.upper())
    if not result:
        raise HTTPException(404, "Unknown tracking code")
    return result


@app.get("/staff/reports", dependencies=[Depends(staff)])
def all_reports():
    return db.list_reports()


@app.patch("/staff/reports/{code}", dependencies=[Depends(staff)])
def update(code: str, body: StatusUpdate):
    if not db.set_status(code.upper(), body.status):
        raise HTTPException(404, "Unknown tracking code")
    return {"code": code.upper(), "status": body.status}

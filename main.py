from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI
from sqlalchemy.orm import Session
from fastapi import HTTPException
from sqlalchemy import func

from database import Site, engine, Check
from scheduler import start_scheduler, stop_scheduler

from pydantic import HttpUrl

@asynccontextmanager
async def lifespan(app: FastAPI):
    start_scheduler()
    try:
        yield
    finally:
        stop_scheduler()


app = FastAPI(lifespan=lifespan)

@app.get("/")
def home():
    return {"message": "Hola, mi API funciona"}

@app.get("/check")
def check(url: str):
    try:
        respuesta = httpx.get(url, follow_redirects=True, timeout=5)
        tiempo_ms = round(respuesta.elapsed.total_seconds() * 1000)
        estado = "up" if respuesta.status_code < 400 else "down"
        return {
            "url": url,
            "status": estado,
            "status_code": respuesta.status_code,
            "response_time_ms": tiempo_ms,
        }
    except httpx.RequestError as e:
        return {"url": url, "status": "down", "error": str(e)}

@app.post("/sites")
def add_site(url : HttpUrl):
    with Session(engine) as session:
        new_site = Site(url= str(url))
        session.add(new_site)
        session.commit()
        return {"message": f"Sitio {url} agregado exitosamente."}


@app.get("/sites")
def get_sites():
    with Session(engine) as session:
        sites = session.query(Site).all()
        return [{"id": site.id, "url": site.url} for site in sites]


@app.delete("/sites/{site_id}")
def delete_site(site_id: int):
    with Session(engine) as session:
        site = session.query(Site).filter(Site.id == site_id).first()
        if site:
            session.delete(site)
            session.commit()
            return {"message": f"Sitio con ID {site_id} eliminado exitosamente."}
        else:
            raise HTTPException(status_code=404, detail=f"No se encontró un sitio con ID {site_id}.")


@app.post("/sites/{site_id}/check")
def check_site(site_id: int):
    with Session(engine) as session:
        site = session.query(Site).filter(Site.id == site_id).first()
        if not site:
            raise HTTPException(status_code=404, detail=f"No se encontró un sitio con ID {site_id}.")
        
        try:
            respuesta = httpx.get(site.url, follow_redirects=True, timeout=5)
            tiempo_ms = round(respuesta.elapsed.total_seconds() * 1000)
            estado = "up" if respuesta.status_code < 400 else "down"
            
            
            new_check = Check(
                site_id=site.id,
                status=estado,
                status_code=respuesta.status_code,
                response_time_ms=tiempo_ms
            )
            session.add(new_check)
            session.commit()

            return {
                "url": site.url,
                "status": estado,
                "status_code": respuesta.status_code,
                "response_time_ms": tiempo_ms,
            }
        except httpx.RequestError as e:
            try:
                new_check = Check(
                    site_id=site.id,
                    status="down",
                    status_code=None,
                    response_time_ms=None
                )
                session.add(new_check)
                session.commit()
            except Exception as db_error:
                raise HTTPException(status_code=500, detail=f"Error al guardar el registro de verificación: {str(db_error)}")
        
            return {"url": site.url, "status": "down", "error": str(e)}

@app.get("/sites/{site_id}/checks")
def get_checks(site_id: int):
    with Session(engine) as session:
        site = session.query(Site).filter(Site.id == site_id).first()
        if not site:
            raise HTTPException(status_code=404, detail=f"No se encontró un sitio con ID {site_id}.")
        
        registros = session.query(Check).filter(Check.site_id == site_id).order_by(Check.checked_at.desc()).all()
        return [
            {
                "id": registro.id,
                "status": registro.status,
                "status_code": registro.status_code,
                "response_time_ms": registro.response_time_ms,
                "checked_at": registro.checked_at.isoformat(),
            }
            for registro in registros
        ]


@app.get("/sites/{site_id}/stats")
def get_stats(site_id : int):
    with Session(engine) as session:
        site = session.query(Site).filter(Site.id == site_id).first()
        if not site:
            raise HTTPException(status_code=404, detail=f"No se encontró un sitio con ID {site_id}.")

        registros = session.query(Check).filter(Check.site_id == site_id).count()
        up_count= session.query(Check).filter(Check.site_id == site_id).filter(Check.status == "up").count()
        down_count = session.query(Check).filter(Check.site_id == site_id).filter(Check.status == "down").count()
        total_checks = registros
        uptime_percentage = round((up_count / total_checks) * 100, 1) if total_checks > 0 else None
        avg_response_time = session.query(Check).filter(Check.site_id == site_id).filter(Check.status == "up").with_entities(func.avg(Check.response_time_ms)).scalar()
        
        
        return{
        
        "total_checks": total_checks,
        "up": up_count,
        "down": down_count,
        "uptime_percentage": uptime_percentage,
        "avg_response_time": avg_response_time
        }
   
        
   


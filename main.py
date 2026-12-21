import httpx
from fastapi import FastAPI
from sqlalchemy.orm import Session
from fastapi import HTTPException

from database import Site, engine
app = FastAPI()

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
def add_site(url : str):
    with Session(engine) as session:
        new_site = Site(url=url)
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
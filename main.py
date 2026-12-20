import httpx
from fastapi import FastAPI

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
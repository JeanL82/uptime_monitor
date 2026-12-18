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
        return {"url": url, "status": "up", "status_code": respuesta.status_code}
    except httpx.RequestError as e:
        return {"url": url, "status": "down", "error": str(e)}
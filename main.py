import httpx
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def home():
    return {"message": "Hola, mi API funciona"}

@app.get("/check")
def check(url: str):
    respuesta = httpx.get(url, follow_redirects=True)
    return {"url": url, "status_code": respuesta.status_code}

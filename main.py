import os

# Vercel only permits writes inside /tmp
os.environ["U2NET_HOME"] = "/tmp/.u2net"

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from rembg import new_session, remove

app = FastAPI(title="AI Background Remover")

# Load lightweight 4.7 MB model for fast serverless cold starts
ai_session = new_session("u2netp")

app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
async def serve_home():
    return FileResponse("static/index.html")


@app.post("/api/remove-bg")
async def remove_background(file: UploadFile = File(...)):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Please upload a valid image file.")

    image_bytes = await file.read()
    if len(image_bytes) > 4 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Image size must be under 4 MB on Vercel.")

    try:
        output_bytes = remove(image_bytes, session=ai_session)
        return Response(content=output_bytes, media_type="image/png")
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"AI processing failed: {exc}")

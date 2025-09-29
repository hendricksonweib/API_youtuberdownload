import os
import shutil
import asyncio
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import yt_dlp
import zipfile
from datetime import datetime

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

TEMP_DIR = Path("temp_downloads")
TEMP_DIR.mkdir(exist_ok=True)

class PlaylistRequest(BaseModel):
    url: str

def clean_filename(name: str) -> str:
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        name = name.replace(char, '_')
    return name[:200]

@app.post("/download")
async def download_playlist(request: PlaylistRequest):
    playlist_url = request.url
    
    if not playlist_url:
        raise HTTPException(status_code=400, detail="URL da playlist não fornecida")
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    download_dir = TEMP_DIR / f"playlist_{timestamp}"
    download_dir.mkdir(exist_ok=True)
    
    try:
        ydl_opts = {
            'format': 'bestaudio/best',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '320',
            }],
            'outtmpl': str(download_dir / '%(title)s.%(ext)s'),
            'ignoreerrors': True,
            'no_warnings': True,
            'quiet': False,
            'extract_flat': False,
            'nocheckcertificate': True,
            'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'extractor_args': {
                'youtube': {
                    'player_client': ['android', 'web'],
                    'skip': ['dash', 'hls']
                }
            },
            'http_headers': {
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'en-us,en;q=0.5',
                'Sec-Fetch-Mode': 'navigate',
            },
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(playlist_url, download=True)
            
            if not info:
                raise HTTPException(status_code=400, detail="Não foi possível extrair informações da playlist")
        
        mp3_files = list(download_dir.glob("*.mp3"))
        
        if not mp3_files:
            raise HTTPException(status_code=404, detail="Nenhum arquivo MP3 foi baixado")
        
        zip_filename = f"playlist_{timestamp}.zip"
        zip_path = TEMP_DIR / zip_filename
        
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for mp3_file in mp3_files:
                zipf.write(mp3_file, mp3_file.name)
        
        def iterfile():
            with open(zip_path, mode="rb") as file_like:
                yield from file_like
        
        async def cleanup():
            await asyncio.sleep(5)
            try:
                if download_dir.exists():
                    shutil.rmtree(download_dir)
                if zip_path.exists():
                    os.remove(zip_path)
            except Exception as e:
                print(f"Erro ao limpar arquivos: {e}")
        
        asyncio.create_task(cleanup())
        
        return StreamingResponse(
            iterfile(),
            media_type="application/zip",
            headers={
                "Content-Disposition": f"attachment; filename={zip_filename}"
            }
        )
        
    except yt_dlp.utils.DownloadError as e:
        if download_dir.exists():
            shutil.rmtree(download_dir)
        raise HTTPException(status_code=400, detail=f"Erro ao baixar: {str(e)}")
    except Exception as e:
        if download_dir.exists():
            shutil.rmtree(download_dir)
        raise HTTPException(status_code=500, detail=f"Erro interno: {str(e)}")

@app.get("/")
async def root():
    return {"message": "YouTube Playlist to MP3 Downloader API", "status": "running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

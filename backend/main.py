from fastapi import FastAPI, Query
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import sqlite3
import os
from pydantic import BaseModel
from typing import List, Optional

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'lotr_soundboard.db')
AUDIO_DIR = os.path.join(os.path.dirname(__file__), '..')

app.mount("/audio", StaticFiles(directory=AUDIO_DIR), name="audio")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.get("/api/categories")
def get_categories():
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT DISTINCT tag_category FROM Tags")
    categories = [row['tag_category'] for row in c.fetchall()]
    
    result = []
    for cat in categories:
        c.execute("SELECT tag_name FROM Tags WHERE tag_category = ?", (cat,))
        tags = [row['tag_name'] for row in c.fetchall()]
        result.append({"category": cat, "tags": tags})
    return result

@app.get("/api/tracks")
def get_tracks(search: Optional[str] = None, tags: Optional[str] = None):
    conn = get_db()
    c = conn.cursor()
    query = "SELECT track_id, track_name, path FROM Tracks WHERE 1=1"
    params = []

    if search:
        query += " AND track_name LIKE ?"
        params.append(f"%{search}%")

    if tags:
        # Expected format: "Category:Tag,Category2:Tag2"
        tag_list = tags.split(',')
        for t in tag_list:
            if ':' in t:
                cat, name = t.split(':', 1)
                query += " AND track_id IN (SELECT track_id FROM TrackTags JOIN Tags ON TrackTags.tag_id = Tags.tag_id WHERE Tags.tag_name = ? AND Tags.tag_category = ?)"
                params.extend([name, cat])
                
    query += " ORDER BY film_number, disc_number, track_number"
    c.execute(query, tuple(params))
    
    results = []
    for row in c.fetchall():
        path = row['path'].replace('\\', '/')
        # Make the path relative to the audio mount point and ensure no leading slash avoids double slash in url
        if path.startswith('/'):
            path = path[1:]
        results.append({
            "id": row['track_id'],
            "name": row['track_name'],
            "url": f"/audio/{path}"
        })
    return results

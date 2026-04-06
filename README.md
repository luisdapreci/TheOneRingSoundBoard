# 🧙 The One Ring SoundBoard

A cinematic, browser-based soundboard for the complete music of *The Lord of the Rings* and *The Hobbit* film trilogies, scored by Howard Shore. Browse, search, filter, and play tracks directly in your browser with a dark, gold-accented UI inspired by Middle-earth.

---

## ✨ Features

- 🔍 **Search** tracks by name in real-time
- 🏷️ **Filter** by tags (film, mood, character, etc.) using category dropdowns
- ▶️ **Playback controls** — Play, Pause, Stop, and Loop
- 🔊 **Volume slider** in the persistent bottom player bar
- 💎 **Glassmorphism UI** with a gold glow aesthetic, Ringbearer typography, and smooth animations
- 📂 The track library is powered by a local **SQLite database** (`lotr_soundboard.db`) with tagging support

---

## 🏗️ Architecture

The project is split into two parts that work together:

```
TheOneRingSoundBoard/
├── backend/              # Python FastAPI server
│   ├── main.py           # REST API + static audio file serving
│   └── requirements.txt  # fastapi, uvicorn
├── frontend/             # React + Vite web app
│   ├── src/
│   │   ├── App.jsx       # Main application component
│   │   ├── index.css     # Global styles & design system
│   │   └── main.jsx      # React entry point
│   ├── index.html
│   └── package.json
├── lotr_soundboard.db    # SQLite database (tracks + tags)
├── start.bat             # One-click launcher for Windows
├── OST The Hobbit (mp3)/ # Hobbit trilogy audio files
└── The Lord of the Rings - The Complete Recordings/  # LOTR trilogy audio files
```

### Backend (`/backend`)

- **FastAPI** server running on `http://localhost:8000`
- Serves two REST API endpoints:
  - `GET /api/categories` — Returns all tag categories and their tags
  - `GET /api/tracks?search=...&tags=...` — Returns filtered/sorted tracks
- Mounts the parent directory as `/audio` to serve `.mp3` files as static assets
- Reads from `lotr_soundboard.db` (SQLite), joining `Tracks`, `Tags`, and `TrackTags` tables

### Frontend (`/frontend`)

- **React 19** with **Vite 8** for fast development
- Communicates with the backend via `fetch` calls proxied to `localhost:8000`
- Renders a responsive card grid of tracks
- Persistent bottom player bar uses the Web Audio API (`<audio>` element via `useRef`)
- Styled with pure CSS and Google Fonts (`Inter`) + a custom `Ringbearer` font

### Database Schema (SQLite)

| Table       | Key Columns                                           |
|-------------|-------------------------------------------------------|
| `Tracks`    | `track_id`, `track_name`, `path`, `film_number`, `disc_number`, `track_number` |
| `Tags`      | `tag_id`, `tag_name`, `tag_category`                 |
| `TrackTags` | `track_id`, `tag_id`                                 |

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.10+**
- **Node.js 18+** and **npm**
- Your own copies of the LOTR / Hobbit MP3 files placed in the correct audio directories

### 1. Install Backend Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Install Frontend Dependencies

```bash
cd frontend
npm install
```

### 3. Launch the Application

**Option A — One-click (Windows):**

Simply double-click `start.bat`. It will:
1. Start the FastAPI backend in a minimized window on port `8000`
2. Start the Vite frontend dev server in a minimized window on port `5173`
3. Wait 3 seconds, then open `http://localhost:5173` in your default browser

**Option B — Manual:**

```bash
# Terminal 1 — Backend
cd backend
python -m uvicorn main:app --port 8000

# Terminal 2 — Frontend
cd frontend
npm run dev
```

Then navigate to **http://localhost:5173**.

### Shutting Down

Close the two minimized console windows that `start.bat` opened (labeled *LOTR Backend* and *LOTR Frontend*).

---

## 🎵 Audio File Layout

The backend serves audio straight from the project root. Track paths in the database are relative to the project root. The expected folder structure for audio is:

```
The Lord of the Rings - The Complete Recordings/
├── 01 - The Fellowship of the Ring/
├── 02 - The Two Towers/
└── 03 - The Return Of The King/

OST The Hobbit (mp3)/
├── 2012 - The Hobbit. An Unexpected Journey/
├── 2013 - The Hobbit. The Desolation of Smaug/
└── 2014 - The Hobbit. The Battle of the Five Armies/
```

> **Note:** Audio files (`.mp3`, `.wav`, etc.) are excluded from version control via `.gitignore` and must be provided separately.

---

## 🖥️ Legacy Tkinter App

An earlier standalone desktop version of the soundboard (`lotr_soundboard_recovered.py`) is also included. It was originally distributed as a portable `.exe` and uses **Tkinter** for the GUI and **pygame-ce** for audio playback.

To run it:

```bash
pip install pygame-ce mutagen
python lotr_soundboard_recovered.py
```

This version does **not** require the backend server or a browser — it runs as a native desktop application.

---

## 🛠️ Tech Stack

| Layer     | Technology                    |
|-----------|-------------------------------|
| Backend   | Python, FastAPI, Uvicorn, SQLite |
| Frontend  | React 19, Vite 8, Vanilla CSS |
| Fonts     | Inter (Google Fonts), Ringbearer (CDN Fonts) |
| Legacy UI | Python Tkinter + pygame-ce    |

---

## 📝 License

This project is a personal fan tool. All music belongs to its respective rights holders (Howard Shore / Warner Bros.). No audio files are distributed with this repository.

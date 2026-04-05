import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import pygame
import os
import sys
from mutagen.mp3 import MP3
import time

if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

BASE_PATH = BASE_DIR
DB_PATH = os.path.join(BASE_DIR, 'lotr_soundboard.db')

current_track_duration = 0
is_paused = False
loop_enabled = False
current_volume = 0.5

pygame.mixer.init()
conn = sqlite3.connect(DB_PATH)
track_display_map = {}

def get_tags_for_track(track_id):
    c = conn.cursor()
    c.execute("""
        SELECT Tags.tag_category, Tags.tag_name 
        FROM Tags 
        JOIN TrackTags ON Tags.tag_id = TrackTags.tag_id 
        WHERE TrackTags.track_id = ?
    """, (track_id,))
    return c.fetchall()

def get_tag_categories():
    c = conn.cursor()
    c.execute("SELECT DISTINCT tag_category FROM Tags")
    return [row[0] for row in c.fetchall()]

def get_tags_by_category(category):
    c = conn.cursor()
    c.execute("SELECT tag_name FROM Tags WHERE tag_category = ?", (category,))
    return [row[0] for row in c.fetchall()]

def get_tag_id(tag_name, category):
    c = conn.cursor()
    c.execute("SELECT tag_id FROM Tags WHERE tag_name = ? AND tag_category = ?", (tag_name, category))
    row = c.fetchone()
    return row[0] if row else None

def get_filtered_tracks(search_text, selected_tags):
    c = conn.cursor()
    query = "SELECT track_id, track_name, path FROM Tracks WHERE 1=1"
    params = []

    if search_text:
        query += " AND track_name LIKE ?"
        params.append(f"%{search_text}%")

    for category, tag in selected_tags.items():
        if tag:
            query += f" AND track_id IN (SELECT track_id FROM TrackTags JOIN Tags ON TrackTags.tag_id = Tags.tag_id WHERE Tags.tag_name = ? AND Tags.tag_category = ?)"
            params.extend([tag, category])
            
    query += " ORDER BY film_number, disc_number, track_number"
    c.execute(query, tuple(params))
    return c.fetchall()

def show_tooltip(event, text):
    global tooltip_window
    if tooltip_window:
        return
    x, y, _, _ = root.bbox("insert")
    x += root.winfo_rootx() + 25
    y += root.winfo_rooty() + 25
    tooltip_window = tk.Toplevel(root)
    tooltip_window.wm_overrideredirect(True)
    tooltip_window.wm_geometry(f"+{x}+{y}")
    label = tk.Label(tooltip_window, text=text, justify="left", background="#ffffe0", relief="solid", borderwidth=1, font=("Georgia", "8", "normal"))
    label.pack(ipadx=1)

def hide_tooltip(event):
    global tooltip_window
    if tooltip_window:
        tooltip_window.destroy()
        tooltip_window = None

tooltip_window = None

def update_now_playing(track_name):
    now_playing_var.set(f"Now Playing: {track_name}")
    now_playing_full.set(track_name)

def update_time():
    global current_track_duration
    if pygame.mixer.music.get_busy() and not is_paused:
        current_pos = pygame.mixer.music.get_pos() / 1000.0
        # If there's a slider we could update it
    root.after(1000, update_time)

def play_selected_track(event=None):
    global is_paused, current_track_duration
    selection = listbox.curselection()
    if not selection:
        return
        
    track_display = listbox.get(selection[0])
    track_info = track_display_map.get(track_display)
    if not track_info:
        return
        
    track_path = os.path.join(BASE_PATH, track_info['path'])
    if not os.path.exists(track_path):
        messagebox.showerror("Error", f"File not found: {track_path}")
        return
        
    try:
        audio = MP3(track_path)
        current_track_duration = audio.info.length
        pygame.mixer.music.load(track_path)
        pygame.mixer.music.play(loops=-1 if loop_enabled else 0)
        is_paused = False
        update_now_playing(track_info['name'])
    except Exception as e:
        messagebox.showerror("Error", str(e))

def on_track_double_click(event):
    play_selected_track()

def play_or_resume():
    global is_paused
    if is_paused:
        pygame.mixer.music.unpause()
        is_paused = False
    elif not pygame.mixer.music.get_busy():
        play_selected_track()

def pause_track():
    global is_paused
    pygame.mixer.music.pause()
    is_paused = True

def stop_track():
    pygame.mixer.music.stop()
    now_playing_var.set("Ready")

def set_volume(val):
    global current_volume
    current_volume = float(val)
    pygame.mixer.music.set_volume(current_volume)

def update_track_list(event=None):
    search_text = search_var.get()
    selected_tags = {cat: var.get() for cat, var in tag_vars.items()}
    
    tracks = get_filtered_tracks(search_text, selected_tags)
    
    listbox.delete(0, tk.END)
    track_display_map.clear()
    
    for track_id, track_name, path in tracks:
        display_name = track_name
        listbox.insert(tk.END, display_name)
        track_display_map[display_name] = {'id': track_id, 'name': track_name, 'path': path}

def toggle_loop():
    global loop_enabled
    loop_enabled = not loop_enabled
    loop_button.config(text=f"🔁 Loop: {'ON' if loop_enabled else 'OFF'}")
    if pygame.mixer.music.get_busy():
        # Requires restarting to loop properly with pygame
        pos = pygame.mixer.music.get_pos() / 1000.0
        pygame.mixer.music.play(loops=-1 if loop_enabled else 0, start=pos)

root = tk.Tk()
root.title("LOTR Soundboard")
root.geometry("750x850")
root.resizable(False, False)
root.configure(bg="#1e1e1e")

style = ttk.Style()
style.configure("Main.TFrame", background="#1e1e1e")
style.configure("TLabel", background="#1e1e1e", foreground="#f0e6d2", font=("Georgia", 10, "normal"))
style.configure("TButton", font=("Georgia", 10), padding=6, relief="flat", borderwidth=2)
style.map("TButton",
          foreground=[('active', '#ffffff'), ('!active', '#f0e6d2')],
          background=[('active', '#5c4422'), ('!active', '#3a2f1b')],
          relief=[('pressed', 'sunken')])

mainframe = ttk.Frame(root, padding="10", style="Main.TFrame")
mainframe.grid(row=0, column=0, sticky="nsew")
root.grid_rowconfigure(0, weight=1)
root.grid_columnconfigure(0, weight=1)

title_label = ttk.Label(mainframe, text="The One Ring SoundBoard", font=("Ringbearer", 28, "bold"), foreground="#ffd700")
title_label.grid(row=0, column=0, columnspan=3, pady=(0, 10))
title_label.configure(anchor="center")

ttk.Label(mainframe, text="Search", foreground="#ffd700").grid(row=1, column=0, sticky=tk.W, padx=(35, 0))
search_var = tk.StringVar()
search_entry = ttk.Entry(mainframe, width=41, textvariable=search_var)
search_entry.grid(row=1, column=1, columnspan=2, sticky=tk.W)
search_entry.bind("<KeyRelease>", update_track_list)

categories = get_tag_categories()
tag_vars = {}
row_offset = 2

for i, cat in enumerate(categories):
    ttk.Label(mainframe, text=cat, foreground="#ffd700").grid(row=row_offset + i, column=0, sticky=tk.W, padx=(35, 0))
    var = tk.StringVar()
    tag_vars[cat] = var
    tag_options = [""] + get_tags_by_category(cat)
    dropdown = ttk.Combobox(mainframe, textvariable=var, values=tag_options, state="readonly", width=38)
    dropdown.grid(row=row_offset + i, column=1, columnspan=2, sticky=tk.W)
    dropdown.current(0)
    dropdown.bind("<<ComboboxSelected>>", update_track_list)

track_list_frame = tk.Frame(mainframe, bg="#2e2e2e")
track_list_frame.grid(row=row_offset + len(categories) + 1, column=0, columnspan=3, pady=20, padx=35, sticky="nsew")
mainframe.grid_rowconfigure(row_offset + len(categories) + 1, weight=1)

scrollbar = tk.Scrollbar(track_list_frame, orient="vertical")
scrollbar.pack(side="right", fill="y")

listbox = tk.Listbox(track_list_frame, width=60, height=20, bg="#2e2e2e", fg="#f0e6d2", selectbackground="#444", font=("Georgia", 10), yscrollcommand=scrollbar.set)
listbox.pack(side="left", fill="both", expand=True)
scrollbar.config(command=listbox.yview)
listbox.bind("<Double-Button-1>", on_track_double_click)

now_playing_var = tk.StringVar()
now_playing_full = tk.StringVar()
now_playing_var.set("Ready")

now_playing_label = ttk.Label(mainframe, textvariable=now_playing_var, font=("Ringbearer", 16, "bold"), foreground="#ffd700", anchor="center")
now_playing_label.grid(row=row_offset + len(categories) + 2, column=0, columnspan=3, pady=(10, 10))

controls_frame = tk.Frame(mainframe, bg="#1e1e1e")
controls_frame.grid(row=row_offset + len(categories) + 3, column=0, columnspan=3, pady=(0, 20))

ttk.Button(controls_frame, text="▶ Play / Resume", command=play_or_resume).grid(row=0, column=0, padx=5)
ttk.Button(controls_frame, text="⏸ Pause", command=pause_track).grid(row=0, column=1, padx=5)
ttk.Button(controls_frame, text="⏹ Stop", command=stop_track).grid(row=0, column=2, padx=5)

loop_button = ttk.Button(controls_frame, text="🔁 Loop: OFF", command=toggle_loop)
loop_button.grid(row=0, column=3, padx=5)

volume_slider = tk.Scale(controls_frame, from_=0.0, to=1.0, resolution=0.01, orient="horizontal", command=set_volume, bg="#1e1e1e", troughcolor="#3a2f1b", highlightthickness=0, fg="#f0e6d2", length=200)
volume_slider.set(0.5)
volume_slider.grid(row=1, column=0, columnspan=4, pady=(10, 0))

update_track_list()
root.after(1000, update_time)

if __name__ == "__main__":
    root.mainloop()

import { useState, useEffect, useRef } from 'react'
import './index.css'

const LoopIcon = () => <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><polyline points="17 1 21 5 17 9"></polyline><path d="M3 11V9a4 4 0 0 1 4-4h14"></path><polyline points="7 23 3 19 7 15"></polyline><path d="M21 13v2a4 4 0 0 1-4 4H3"></path></svg>;
const StopIcon = () => <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor"><rect x="6" y="6" width="12" height="12"></rect></svg>;
const PlayIcon = () => <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor"><polygon points="7 4 19 12 7 20 7 4"></polygon></svg>;
const PauseIcon = () => <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor"><rect x="6" y="4" width="4" height="16"></rect><rect x="14" y="4" width="4" height="16"></rect></svg>;
const VolumeIcon = () => <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon><path d="M19.07 4.93a10 10 0 0 1 0 14.14M15.54 8.46a5 5 0 0 1 0 7.07"></path></svg>;

function App() {
  const [categories, setCategories] = useState([])
  const [tracks, setTracks] = useState([])
  const [search, setSearch] = useState('')
  const [selectedTags, setSelectedTags] = useState({})
  
  const [currentTrack, setCurrentTrack] = useState(null)
  const [isPlaying, setIsPlaying] = useState(false)
  const [isLooping, setIsLooping] = useState(false)
  const [volume, setVolume] = useState(0.5)
  
  const audioRef = useRef(new Audio())

  useEffect(() => {
    fetch('/api/categories')
      .then(res => res.json())
      .then(data => {
        setCategories(data)
        const initTags = {}
        data.forEach(c => initTags[c.category] = '')
        setSelectedTags(initTags)
      })
      .catch(err => console.error("Error fetching categories", err))
  }, [])

  useEffect(() => {
    let tagQuery = Object.entries(selectedTags)
      .filter(([cat, val]) => val)
      .map(([cat, val]) => `${cat}:${val}`)
      .join(',')
      
    const params = new URLSearchParams()
    if (search) params.append('search', search)
    if (tagQuery) params.append('tags', tagQuery)
    
    fetch(`/api/tracks?${params.toString()}`)
      .then(res => res.json())
      .then(data => setTracks(data))
      .catch(err => console.error("Error fetching tracks", err))
  }, [search, selectedTags])

  useEffect(() => {
    audioRef.current.volume = volume
    audioRef.current.loop = isLooping
  }, [volume, isLooping])

  useEffect(() => {
    const audio = audioRef.current
    const handleEnded = () => {
      if (!isLooping) setIsPlaying(false)
    }
    audio.addEventListener('ended', handleEnded)
    return () => audio.removeEventListener('ended', handleEnded)
  }, [isLooping])

  const handlePlayPause = () => {
    if (!currentTrack) return
    if (isPlaying) {
      audioRef.current.pause()
      setIsPlaying(false)
    } else {
      audioRef.current.play()
      setIsPlaying(true)
    }
  }

  const handleStop = () => {
    audioRef.current.pause()
    audioRef.current.currentTime = 0
    setIsPlaying(false)
  }

  const playTrack = (track) => {
    setCurrentTrack(track)
    audioRef.current.src = track.url
    audioRef.current.play()
    setIsPlaying(true)
  }

  const handleTagChange = (category, value) => {
    setSelectedTags(prev => ({ ...prev, [category]: value }))
  }

  return (
    <div className="app-container">
      <div className="header">
        <h1>The One Ring SoundBoard</h1>
      </div>

      <div className="glass-panel controls-bar">
        <input 
          type="text" 
          className="search-input" 
          placeholder="Search for a track..." 
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
        
        <div className="filters-group">
          {categories.map(cat => (
            <div key={cat.category} className="select-wrapper">
              <label>{cat.category}</label>
              <select 
                value={selectedTags[cat.category] || ''}
                onChange={(e) => handleTagChange(cat.category, e.target.value)}
              >
                <option value="">All</option>
                {cat.tags.map(t => (
                  <option key={t} value={t}>{t}</option>
                ))}
              </select>
            </div>
          ))}
        </div>
      </div>

      <div className="track-grid">
        {tracks.map(track => (
          <div 
            key={track.id} 
            className={`glass-panel track-card ${currentTrack?.id === track.id ? 'active' : ''}`}
            onClick={() => playTrack(track)}
          >
            <div className="track-icon">🎜</div>
            <div className="track-info">
              <span className="track-name">{track.name}</span>
            </div>
          </div>
        ))}
      </div>

      <div className="player-bar">
        <div className="player-info">
          {currentTrack ? (
            <div className="now-playing-title">Playing: {currentTrack.name}</div>
          ) : (
            <div style={{ color: 'var(--text-muted)' }}>Ready</div>
          )}
        </div>
        
        <div className="player-controls">
          <button className={`control-btn ${isLooping ? 'active' : ''}`} onClick={() => setIsLooping(!isLooping)} title="Loop">
            <LoopIcon />
          </button>
          <button className="control-btn" onClick={handleStop} title="Stop">
            <StopIcon />
          </button>
          <button className="control-btn play-btn" onClick={handlePlayPause} title={isPlaying ? "Pause" : "Play"}>
            {isPlaying ? <PauseIcon /> : <PlayIcon />}
          </button>
        </div>
        
        <div className="player-settings">
          <span style={{ color: 'var(--primary-gold)', display: 'flex', alignItems: 'center' }}>
            <VolumeIcon />
          </span>
          <input 
            type="range" 
            min="0" max="1" step="0.01" 
            value={volume} 
            onChange={(e) => setVolume(parseFloat(e.target.value))} 
          />
        </div>
      </div>
    </div>
  )
}

export default App

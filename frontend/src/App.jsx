import { useState } from 'react'
import axios from 'axios'
import './App.css'

function App() {
  const [playlistUrl, setPlaylistUrl] = useState('')
  const [loading, setLoading] = useState(false)
  const [progress, setProgress] = useState('')
  const [error, setError] = useState('')

  const API_URL = window.location.hostname === 'localhost' 
    ? 'http://localhost:8000' 
    : `https://${window.location.hostname.replace('-5000', '-8000')}`

  const handleDownload = async () => {
    if (!playlistUrl.trim()) {
      setError('Por favor, insira uma URL válida da playlist')
      return
    }

    setLoading(true)
    setError('')
    setProgress('Iniciando download...')

    try {
      const response = await axios.post(
        `${API_URL}/download`,
        { url: playlistUrl },
        {
          responseType: 'blob',
          onDownloadProgress: (progressEvent) => {
            if (progressEvent.total) {
              const percentCompleted = Math.round((progressEvent.loaded * 100) / progressEvent.total)
              setProgress(`Baixando: ${percentCompleted}%`)
            } else {
              setProgress('Processando...')
            }
          }
        }
      )

      const blob = new Blob([response.data], { type: 'application/zip' })
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `playlist_${Date.now()}.zip`
      document.body.appendChild(link)
      link.click()
      link.remove()
      window.URL.revokeObjectURL(url)

      setProgress('Download concluído!')
      setPlaylistUrl('')
      
      setTimeout(() => {
        setProgress('')
      }, 3000)
    } catch (err) {
      console.error('Erro no download:', err)
      setError(err.response?.data?.detail || 'Erro ao baixar a playlist. Verifique a URL e tente novamente.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="app-container">
      <div className="content">
        <h1>🎵 YouTube Playlist para MP3</h1>
        <p className="subtitle">Cole o link da playlist do YouTube e baixe todos os áudios em MP3 (320kbps)</p>
        
        <div className="input-container">
          <input
            type="text"
            placeholder="Cole o link da playlist do YouTube aqui..."
            value={playlistUrl}
            onChange={(e) => setPlaylistUrl(e.target.value)}
            disabled={loading}
            onKeyPress={(e) => e.key === 'Enter' && !loading && handleDownload()}
          />
        </div>

        <button 
          onClick={handleDownload} 
          disabled={loading || !playlistUrl.trim()}
          className="download-btn"
        >
          {loading ? 'Processando...' : 'Baixar MP3'}
        </button>

        {progress && (
          <div className="progress-container">
            <div className="progress-bar">
              <div className="progress-fill"></div>
            </div>
            <p className="progress-text">{progress}</p>
          </div>
        )}

        {error && (
          <div className="error-message">
            {error}
          </div>
        )}

        <div className="info-box">
          <h3>Como usar:</h3>
          <ol>
            <li>Copie o link de uma playlist do YouTube</li>
            <li>Cole o link no campo acima</li>
            <li>Clique em "Baixar MP3"</li>
            <li>Aguarde o processamento</li>
            <li>O arquivo ZIP será baixado automaticamente</li>
          </ol>
        </div>
      </div>
    </div>
  )
}

export default App

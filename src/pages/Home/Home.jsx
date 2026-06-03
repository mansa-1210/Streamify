import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import './Home.css'
import Navbar from '../../components/Navbar/Navbar'
import hero_banner from '../../assets/hero_banner.jpg'
import play_icon from '../../assets/play_icon.png'
import info_icon from '../../assets/info_icon.png'
import TitleCards from '../../components/TitileCards/TitleCards'
import Footer from '../../components/Footer/Footer'
import { useSearchParams } from 'react-router-dom'
import {
  fetchTMDBSearch,
  prefetchEndpoints,
  HOME_ENDPOINTS,
  TV_ENDPOINTS,
  MOVIE_ENDPOINTS,
} from '../../api/tmdb'
import VideoModal from '../../components/VideoModal/VideoModal'
import MovieModal from '../../components/MovieModal/MovieModal'
import MyList from '../../components/MyList/MyList'

// Kick off ALL endpoint fetches the moment this module is imported —
// before React renders a single TitleCards. By the time the user sees the
// Home page, the network responses are already in-flight (or in-cache).
prefetchEndpoints([...new Set([...HOME_ENDPOINTS, ...TV_ENDPOINTS, ...MOVIE_ENDPOINTS])])

// ─── Constants outside component — never recreated ───────────────────────────
const MY_LIST_STORAGE_KEY = 'netflixCloneMyList'

function getMovieId(movie) {
  if (movie.id) return movie.id
  const label = movie.title || movie.name || ''
  return label.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/(^-|-$)/g, '')
}

const prepareMovieForList = (movie) => ({ ...movie, id: getMovieId(movie) })

function loadSavedMyList() {
  try {
    const saved = JSON.parse(localStorage.getItem(MY_LIST_STORAGE_KEY) || '[]')
    return Array.isArray(saved) ? saved : []
  } catch { return [] }
}

const featuredMovie = {
  name: 'The Protector',
  genre: 'Action, Drama',
  year: '2018',
  rating: '8.5/10',
  duration: '2h 10m',
  description: 'Discovering his ties to a secret ancient order, a young man living in modern Istanbul embarks on a quest to save the city from an immortal enemy.',
  image: hero_banner,
  id: 'the-protector',
  trailerKey: '80dqOwAOhbo',
  trailerAvailable: true,
}
// ─────────────────────────────────────────────────────────────────────────────

const Home = () => {
  const [searchParams]  = useSearchParams()
  const view            = searchParams.get('view') || 'home'
  const [searchQuery, setSearchQuery]   = useState('')
  const [searchResults, setSearchResults] = useState([])
  const [selectedMovie, setSelectedMovie] = useState(null)
  const [videoMovie, setVideoMovie]       = useState(null)
  const [myListMovies, setMyListMovies]   = useState(loadSavedMyList)
  const debounceRef = useRef(null)

  // Persist My List
  useEffect(() => {
    localStorage.setItem(MY_LIST_STORAGE_KEY, JSON.stringify(myListMovies))
  }, [myListMovies])

  // Debounced search — 400 ms after last keystroke
  useEffect(() => {
    clearTimeout(debounceRef.current)
    const query = searchQuery.trim()
    if (!query) { setSearchResults([]); return }
    debounceRef.current = setTimeout(() => {
      fetchTMDBSearch(query).then(setSearchResults)
    }, 400)
    return () => clearTimeout(debounceRef.current)
  }, [searchQuery])

  // ── Stable callbacks ────────────────────────────────────────────────────────
  const openMovieModal = useCallback((movie) => setSelectedMovie(prepareMovieForList(movie)), [])
  const openVideoModal = useCallback((movie) => setVideoMovie(prepareMovieForList(movie)), [])

  const isInMyList = useCallback((movieOrId) => {
    const id = typeof movieOrId === 'string' ? movieOrId : getMovieId(movieOrId)
    return myListMovies.some((m) => m.id === id)
  }, [myListMovies])

  const toggleMyList = useCallback((movie) => {
    const norm = prepareMovieForList(movie)
    setMyListMovies((cur) =>
      cur.some((m) => m.id === norm.id)
        ? cur.filter((m) => m.id !== norm.id)
        : [...cur, norm]
    )
  }, [])

  const removeFromMyList = useCallback((movieOrId) => {
    const id = typeof movieOrId === 'string' ? movieOrId : getMovieId(movieOrId)
    setMyListMovies((cur) => cur.filter((m) => m.id !== id))
  }, [])

  // Single stable props object — TitleCards wrapped in React.memo won't
  // re-render unless myListMovies actually changes (isInMyList dep)
  const cardListProps = useMemo(() => ({
    onMovieSelect: openMovieModal,
    onToggleMyList: toggleMyList,
    isInMyList,
  }), [openMovieModal, toggleMyList, isInMyList])
  // ───────────────────────────────────────────────────────────────────────────

  return (
    <div className='home'>
      <Navbar searchQuery={searchQuery} onSearchChange={setSearchQuery}/>

      <div className="page-content">
        {searchQuery.trim() ? (
          <div className="more-cards search-results">
            <h1>Search Results</h1>
            {searchResults.length > 0 ? (
              <TitleCards
                title={`${searchResults.length} match${searchResults.length === 1 ? '' : 'es'} found`}
                cards={searchResults}
                {...cardListProps}
              />
            ) : (
              <div className="no-movies">No Movies Found</div>
            )}
          </div>
        ) : view === 'home' && (
          <>
            <div className="hero">
              <img src={hero_banner} alt="" className='banner-img'/>
              <div className="hero-caption">
                <div style={{ marginBottom: '10px', fontWeight: 'bold', letterSpacing: '4px', fontSize: '14px' }}>
                  <span style={{ color: '#e50914' }}>S</span><span style={{ color: '#fff' }}>TREAMIFY SERIES</span>
                </div>
                <div className='caption-img' style={{ display: 'flex', alignItems: 'center', marginBottom: '30px' }}>
                  <span style={{ fontFamily: 'Georgia, serif', fontWeight: 700, color: '#fff', fontSize: 'clamp(36px, 6vw, 72px)', lineHeight: 1.1, textTransform: 'uppercase', letterSpacing: '2px', textShadow: '2px 2px 8px rgba(0,0,0,0.8)' }}>THE<br/>PROTECTOR</span>
                </div>
                <p>Discovering his ties to a secret ancient order, a young man living in modern Istanbul embarks on a quest to save the city from an immortal enemy.</p>
                <div className="hero-btns">
                  <button className='btn' onClick={() => openVideoModal(featuredMovie)}>
                    <img src={play_icon} alt=""/>Play
                  </button>
                  <button className='btn dark-btn' onClick={() => openMovieModal(featuredMovie)}>
                    <img src={info_icon} alt=""/>More Info
                  </button>
                  <button
                    className={`btn list-hero-btn ${isInMyList(featuredMovie) ? 'added' : ''}`}
                    onClick={() => toggleMyList(featuredMovie)}
                  >
                    {isInMyList(featuredMovie) ? 'Added' : '+ My List'}
                  </button>
                </div>
                <TitleCards title={"Popular on Streamify"} category={"now_playing"} {...cardListProps}/>
              </div>
            </div>
            <div className="more-cards">
              <TitleCards title={"Blockbuster Movies"}  category={"top_rated"} mode="reverse"  {...cardListProps}/>
              <TitleCards title={"Only on Streamify"}     category={"popular"}   mode="shuffle"  {...cardListProps}/>
              <TitleCards title={"Upcoming"}            category={"upcoming"}  mode="offset"   {...cardListProps}/>
              <TitleCards title={"Top Picks for You"}   category={"now_playing"} mode="reverse" {...cardListProps}/>
            </div>
          </>
        )}

        {view === 'tvshows' && !searchQuery.trim() && (
          <div className="more-cards">
            <h1 style={{marginLeft:'20px',marginTop:'20px'}}>TV Shows</h1>
            <TitleCards title={"Popular TV Shows"}    category={"tv/popular"}     mode="normal"  {...cardListProps}/>
            <TitleCards title={"Top Rated TV Shows"}  category={"tv/top_rated"}   mode="reverse" {...cardListProps}/>
            <TitleCards title={"On The Air"}          category={"tv/on_the_air"}  mode="shuffle" {...cardListProps}/>
            <TitleCards title={"Airing Today"}        category={"tv/airing_today"} mode="offset" {...cardListProps}/>
          </div>
        )}

        {view === 'movies' && !searchQuery.trim() && (
          <div className="more-cards">
            <h1 style={{marginLeft:'20px',marginTop:'20px'}}>Movies</h1>
            <TitleCards title={"Popular Movies"}   category={"popular"}     mode="normal"  {...cardListProps}/>
            <TitleCards title={"Top Rated Movies"} category={"top_rated"}   mode="reverse" {...cardListProps}/>
            <TitleCards title={"Upcoming Movies"}  category={"upcoming"}    mode="shuffle" {...cardListProps}/>
            <TitleCards title={"Now Playing"}      category={"now_playing"} mode="offset"  {...cardListProps}/>
          </div>
        )}

        {view === 'newpopular' && !searchQuery.trim() && (
          <div className="more-cards">
            <h1 style={{marginLeft:'20px',marginTop:'20px'}}>New &amp; Popular</h1>
            <TitleCards title={"Recently Released"} category={"upcoming"}   mode="normal"  {...cardListProps}/>
            <TitleCards title={"Popular Now"}        category={"popular"}   mode="shuffle" {...cardListProps}/>
            <TitleCards title={"Trending"}           category={"top_rated"} mode="reverse" {...cardListProps}/>
          </div>
        )}

        {view === 'mylist' && !searchQuery.trim() && (
          <MyList movies={myListMovies} onMovieSelect={openMovieModal} onRemove={removeFromMyList}/>
        )}

        {view === 'languages' && !searchQuery.trim() && (
          <div className="more-cards">
            <h1 style={{marginLeft:'20px',marginTop:'20px'}}>Browse by Language</h1>
            <TitleCards title={"English Movies"} category={"popular"}   mode="normal"  {...cardListProps}/>
            <TitleCards title={"Hindi Movies"}   category={"top_rated"} mode="reverse" {...cardListProps}/>
            <TitleCards title={"Spanish Movies"} category={"upcoming"}  mode="shuffle" {...cardListProps}/>
          </div>
        )}
      </div>

      <Footer/>

      {selectedMovie && (
        <MovieModal
          movie={selectedMovie}
          onClose={() => setSelectedMovie(null)}
          onPlay={(movie) => { setSelectedMovie(null); openVideoModal(movie) }}
          onToggleMyList={toggleMyList}
          isInMyList={isInMyList}
        />
      )}
      {videoMovie && <VideoModal movie={videoMovie} onClose={() => setVideoMovie(null)}/>}
    </div>
  )
}

export default Home

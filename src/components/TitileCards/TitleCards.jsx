import React, { useEffect, useRef, useState, useMemo, memo } from 'react'
import './TitleCards.css'
import { Link } from 'react-router-dom'
import { fetchTMDB } from '../../api/tmdb'
import cards_data from '../../assets/cards/Cards_data'

// Hoisted outside the component — stable reference, never triggers re-renders
function getMovieId(card, index = 0) {
  if (card.id) return card.id
  if (card.name) return card.name.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/(^-|-$)/g, '')
  return `local-${index}`
}

const PLACEHOLDER = 'https://via.placeholder.com/240x135?text=No+Image'

const TitleCards = memo(({
  title,
  category,
  mode = 'normal',
  cards,
  onMovieSelect,
  onToggleMyList,
  isInMyList,
}) => {
  const [apiData, setApiData]       = useState([])
  const [useFallback, setUseFallback] = useState(false)
  const cardsRef      = useRef()
  const wheelHandler  = useRef(null)

  // Horizontal scroll via mouse wheel
  useEffect(() => {
    const el = cardsRef.current
    if (!el) return
    const handler = (e) => { e.preventDefault(); el.scrollLeft += e.deltaY }
    el.addEventListener('wheel', handler, { passive: false })
    wheelHandler.current = handler
    return () => el.removeEventListener('wheel', wheelHandler.current)
  }, [])

  // Data fetch — reads from in-memory cache when available (zero network cost)
  useEffect(() => {
    if (cards) { setUseFallback(true); return }

    let cancelled = false
    fetchTMDB(category || 'now_playing')
      .then(results => { if (!cancelled) { setApiData(results); setUseFallback(false) } })
      .catch(()    => { if (!cancelled) setUseFallback(true) })

    // Cleanup prevents a stale setState if the component unmounts mid-fetch
    // (also makes React StrictMode's double-invoke harmless)
    return () => { cancelled = true }
  }, [category, cards])

  // Memoised display list — only recomputed when source data or mode changes
  const displayCards = useMemo(() => {
    const base = (useFallback || cards)
      ? (cards || cards_data).map((c, i) => ({ ...c, id: getMovieId(c, i), isFallback: true }))
      : apiData

    if (mode === 'reverse') return [...base].reverse()
    if (mode === 'shuffle') return [...base].sort((a, b) => {
      const ka = String(a.id || a.name || '')
      const kb = String(b.id || b.name || '')
      return (ka.length % 5) - (kb.length % 5)
    })
    if (mode === 'offset') return [...base.slice(4), ...base.slice(0, 4)]
    return base
  }, [apiData, useFallback, cards, mode])

  const mediaType = category?.startsWith('tv') ? 'tv' : 'movie'

  return (
    <div className='title-cards'>
      <h2>{title || 'Popular on Streamify'}</h2>
      <div className="card-list" ref={cardsRef}>
        {displayCards.map((card, index) => {
          const cardTitle = card.original_title || card.name || 'Movie'
          const cardId    = card.isFallback ? getMovieId(card, index) : card.id
          const cardImage = card.image
            || (card.backdrop_path ? `https://image.tmdb.org/t/p/w500${card.backdrop_path}`
              : card.poster_path   ? `https://image.tmdb.org/t/p/w500${card.poster_path}`
              : PLACEHOLDER)

          const img = (
            <img
              src={cardImage}
              alt={cardTitle}
              loading="lazy"
              decoding="async"
              onError={(e) => { e.target.src = PLACEHOLDER }}
            />
          )

          return (
            <div className="card" key={`${cardId}-${index}`}>
              {onMovieSelect ? (
                <button type="button" className="card-poster" title={cardTitle}
                  onClick={() => onMovieSelect(card)}>
                  {img}<p>{cardTitle}</p>
                </button>
              ) : (
                <Link
                  to={`/player/${cardId}`}
                  state={{ title: cardTitle, mediaType, fallbackTrailer: card.isFallback,
                           trailerKey: card.trailerKey, published_at: card.published_at,
                           trailerAvailable: card.trailerAvailable }}
                  className="card-poster" title={cardTitle}
                >
                  {img}<p>{cardTitle}</p>
                </Link>
              )}
              {onToggleMyList && (
                <button
                  type="button"
                  className={`card-list-btn ${isInMyList?.(cardId) ? 'added' : ''}`}
                  onClick={() => onToggleMyList(card)}
                  aria-label={`${isInMyList?.(cardId) ? 'Remove from' : 'Add to'} My List`}
                >
                  {isInMyList?.(cardId) ? 'Added' : '+ My List'}
                </button>
              )}
            </div>
          )
        })}
      </div>
    </div>
  )
})

export default TitleCards

import React, { useMemo } from 'react'
import './Player.css'
import back_arrow_icon from '../../assets/back_arrow_icon.png'
import { useNavigate, useParams, useLocation } from 'react-router-dom'
import cards_data from '../../assets/cards/Cards_data'

const getMovieId = (movie) => movie.name.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/(^-|-$)/g, '')

const Player = () => {
  const { id } = useParams();
  const location = useLocation();
  const navigate = useNavigate();

  const movie = useMemo(() => {
    return cards_data.find((card) => getMovieId(card) === id) || null;
  }, [id]);

  const movieTitle = location.state?.title || movie?.name || 'Demo Trailer';
  const trailerKey = location.state?.trailerKey || movie?.trailerKey;
  const publishedAt = location.state?.published_at || movie?.published_at || 'Demo';
  const hasTrailer = Boolean(trailerKey);

  return (
    <div className='player'>
      <img 
        src={back_arrow_icon} 
        alt="Back" 
        onClick={() => navigate(-1)}
        style={{ cursor: 'pointer', zIndex: 10 }}
      />

      {!hasTrailer && (
        <div className="player-error">
          <p>Trailer unavailable in this educational demo.</p>
          <button onClick={() => navigate(-1)}>Go Back</button>
        </div>
      )}

      {hasTrailer && (
        <>
          <iframe
            src={`https://www.youtube-nocookie.com/embed/${trailerKey}?autoplay=1&mute=1&rel=0&modestbranding=1`}
            title={movieTitle}
            frameBorder='0'
            referrerPolicy="strict-origin-when-cross-origin"
            allow='accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture'
            allowFullScreen
          />
          <div className="player-info">
            <p>{publishedAt?.slice(0, 10) || 'Demo'}</p>
            <p>{movieTitle}</p>
            <p>Trusted YouTube trailer</p>
          </div>
        </>
      )}
    </div>
  )
}

export default Player

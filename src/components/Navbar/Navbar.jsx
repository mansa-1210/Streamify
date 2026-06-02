import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import './Navbar.css'
import search_icon from '../../assets/search_icon.svg'
import bell_icon from '../../assets/bell_icon.svg'
import caret_icon from '../../assets/caret_icon.svg'
import NotificationDropdown from '../NotificationDropdown/NotificationDropdown'
import { useNavigate } from 'react-router-dom'
import { logout } from '../../firebase'

const DEFAULT_USER    = { username: 'Rakshitha', email: 'demo@example.com' }
const ACTIVE_USER_KEY = 'streamingUiDemoUser'

const INITIAL_NOTIFICATIONS = [
  { id: 1, text: 'New movie added',          read: false },
  { id: 2, text: 'Trending now updated',     read: false },
  { id: 3, text: 'Your watchlist was updated', read: false },
  { id: 4, text: 'New season released',      read: false },
]

const Navbar = ({ searchQuery = '', onSearchChange = () => {} }) => {
  const [navDark,           setNavDark]           = useState(false)
  const [searchOpen,        setSearchOpen]        = useState(false)
  const [notificationOpen,  setNotificationOpen]  = useState(false)
  const [profileOpen,       setProfileOpen]       = useState(false)
  const [notifications,     setNotifications]     = useState(INITIAL_NOTIFICATIONS)
  const [userData,          setUserData]          = useState(DEFAULT_USER)
  const navActionsRef = useRef(null)
  const navigate      = useNavigate()

  // Scroll shadow
  useEffect(() => {
    const onScroll = () => setNavDark(window.scrollY > 80)
    window.addEventListener('scroll', onScroll, { passive: true })
    return () => window.removeEventListener('scroll', onScroll)
  }, [])

  // Load user once
  useEffect(() => {
    const saved = JSON.parse(localStorage.getItem(ACTIVE_USER_KEY) || 'null')
    if (saved) setUserData(saved)
    else navigate('/login')
  }, [navigate])

  // Close dropdowns on outside click
  useEffect(() => {
    const onMouseDown = (e) => {
      if (navActionsRef.current && !navActionsRef.current.contains(e.target)) {
        setNotificationOpen(false)
        setProfileOpen(false)
      }
    }
    document.addEventListener('mousedown', onMouseDown)
    return () => document.removeEventListener('mousedown', onMouseDown)
  }, [])

  // ── Stable callbacks ────────────────────────────────────────────────────────
  const handleNavClick = useCallback((view) => {
    setSearchOpen(false)
    onSearchChange('')
    navigate(view === 'home' ? '/' : `/?view=${view}`)
  }, [navigate, onSearchChange])

  const handleMarkAllRead = useCallback(() => {
    setNotifications((cur) => cur.map((n) => ({ ...n, read: true })))
  }, [])

  const handleLogout = useCallback(async () => {
    setProfileOpen(false)
    await logout()
    localStorage.removeItem(ACTIVE_USER_KEY)
    navigate('/login')
  }, [navigate])

  const toggleNotifications = useCallback(() => {
    setNotificationOpen((cur) => !cur)
    setProfileOpen(false)
  }, [])

  const toggleProfile = useCallback(() => {
    setProfileOpen((cur) => !cur)
    setNotificationOpen(false)
  }, [])

  const handleLogoClick = useCallback(() => {
    onSearchChange('')
    navigate('/')
  }, [navigate, onSearchChange])
  // ───────────────────────────────────────────────────────────────────────────

  // ── Derived values ─────────────────────────────────────────────────────────
  const unreadCount   = useMemo(() => notifications.filter((n) => !n.read).length, [notifications])
  const profileLetter = useMemo(() => (userData.username || userData.email || 'U').trim().charAt(0).toUpperCase(), [userData])
  const securityLabel = useMemo(() => userData.provider ? `${userData.provider} Authentication` : 'Firebase Authentication', [userData])
  // ───────────────────────────────────────────────────────────────────────────

  return (
    <div className={`navbar ${navDark ? 'nav-dark' : ''}`}>
      <div className="navbar-left">
        <button className="brand-logo" onClick={handleLogoClick} aria-label="Streaming UI demo home">
          <span>NETFLIX</span><strong>CLONE</strong>
        </button>
        <ul>
          <li onClick={() => handleNavClick('home')}>Home</li>
          <li onClick={() => handleNavClick('tvshows')}>TV Shows</li>
          <li onClick={() => handleNavClick('movies')}>Movies</li>
          <li onClick={() => handleNavClick('newpopular')}>New &amp; Popular</li>
          <li onClick={() => handleNavClick('mylist')}>My List</li>
          <li onClick={() => handleNavClick('languages')}>Browse by Languages</li>
        </ul>
      </div>

      <div className="navbar-right" ref={navActionsRef}>
        <div className={`search-box ${searchOpen ? 'open' : ''}`}>
          <button
            type="button" className="icon-button"
            onClick={() => setSearchOpen((cur) => !cur)}
            aria-label="Search movies"
          >
            <img src={search_icon} alt="" className='icons'/>
          </button>
          <input
            type="text" placeholder="Search movies"
            value={searchQuery}
            onChange={(e) => onSearchChange(e.target.value)}
          />
          {searchOpen && searchQuery && (
            <button type="button" className="search-clear" onClick={() => onSearchChange('')} aria-label="Clear search">x</button>
          )}
        </div>

        <p>Children</p>

        <div className="notification-wrap">
          <button type="button" className="icon-button notification-button"
            onClick={toggleNotifications} aria-label="Open notifications">
            <img src={bell_icon} alt="" className='icons'/>
            {unreadCount > 0 && <span className="notification-badge">{unreadCount}</span>}
          </button>
          {notificationOpen && (
            <NotificationDropdown notifications={notifications} onMarkAllRead={handleMarkAllRead}/>
          )}
        </div>

        <div className="navbar-profile">
          <button type="button" className="profile-trigger" onClick={toggleProfile}>
            <span className='profile-badge'>{profileLetter}</span>
            <img src={caret_icon} alt=""/>
          </button>
          {profileOpen && (
            <div className="profile-dropdown">
              <p><span>Username</span>{userData.username}</p>
              <p><span>Email</span>{userData.email}</p>
              <p><span>Security</span>{securityLabel}</p>
              <button type="button" onClick={handleLogout}>Logout</button>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default Navbar

/**
 * src/api/tmdb.js
 * Centralised TMDB API layer.
 *
 * Auth     : v4 Bearer token (VITE_TMDB_TOKEN) with v3 api_key fallback
 * Cache    : module-level Map — survives React StrictMode double-invoke
 *            because the Map is outside the React tree entirely
 * Inflight : one Promise per endpoint — 10+ TitleCards mounting at the same
 *            tick share a single fetch, not 10 parallel ones
 * Prefetch : call prefetchHomeEndpoints() as early as possible (module import
 *            time in Home.jsx) so data is already arriving before first render
 */

// Public read-only TMDB Bearer token — safe to embed in a client-side portfolio app.
// env var takes precedence if provided (e.g. Vercel environment variables).
const TMDB_TOKEN_FALLBACK = 'eyJhbGciOiJIUzI1NiJ9.eyJhdWQiOiIwODAzMmVmYzNjODlkYTBhZDNiNzJhYzcwODhkMTE3OSIsIm5iZiI6MTc3ODc0Mjg2OS45MTM5OTk4LCJzdWIiOiI2YTA1NzY1NWI3ZmY0ZWE3MTc0NjllMTIiLCJzY29wZXMiOlsiYXBpX3JlYWQiXSwidmVyc2lvbiI6MX0.2NZKu2H4uBNL7JW34kJI1pDIrMTgAqS-rsNZ3dcsnpw'
const TMDB_TOKEN  = import.meta.env.VITE_TMDB_ACCESS_KEY || import.meta.env.VITE_TMDB_TOKEN || TMDB_TOKEN_FALLBACK
const TMDB_API_KEY = import.meta.env.VITE_TMDB_API_KEY || ''

// Session-length TTL — data never goes stale within a single browser session.
// Raise to Infinity if you want true "fetch once ever per tab".
const TTL = 30 * 60 * 1000 // 30 minutes

const cache   = new Map() // endpoint → { data: [], ts: number }
const inflight = new Map() // endpoint → Promise<[]>

// ---------------------------------------------------------------------------
// Internal helpers
// ---------------------------------------------------------------------------

function buildHeaders() {
  if (TMDB_TOKEN) {
    return { accept: 'application/json', Authorization: `Bearer ${TMDB_TOKEN}` }
  }
  return { accept: 'application/json' }
}

function buildUrl(endpoint) {
  const base = endpoint.startsWith('tv/')
    ? `https://api.themoviedb.org/3/${endpoint}`
    : `https://api.themoviedb.org/3/movie/${endpoint}`

  const sep = '?'
  const common = `language=en-US&page=1`

  // Use api_key param only when no Bearer token is available
  if (!TMDB_TOKEN && TMDB_API_KEY) {
    return `${base}${sep}api_key=${TMDB_API_KEY}&${common}`
  }
  return `${base}${sep}${common}`
}

// ---------------------------------------------------------------------------
// Public API
// ---------------------------------------------------------------------------

/**
 * Fetch a TMDB list endpoint. Returns a Promise<Array>.
 * Subsequent calls for the same endpoint within TTL return from cache instantly.
 * Concurrent calls for the same endpoint share the single in-flight Promise.
 */
export function fetchTMDB(endpoint) {
  const hit = cache.get(endpoint)
  if (hit && Date.now() - hit.ts < TTL) {
    return Promise.resolve(hit.data)
  }

  const flying = inflight.get(endpoint)
  if (flying) return flying

  const promise = fetch(buildUrl(endpoint), { headers: buildHeaders() })
    .then(res => {
      if (!res.ok) throw new Error(`TMDB ${res.status}: ${endpoint}`)
      return res.json()
    })
    .then(json => {
      const results = json.results || []
      cache.set(endpoint, { data: results, ts: Date.now() })
      inflight.delete(endpoint)
      return results
    })
    .catch(err => {
      inflight.delete(endpoint)
      throw err
    })

  inflight.set(endpoint, promise)
  return promise
}

/**
 * Search — not cached (queries are unbounded).
 * Caller is responsible for debouncing.
 */
export function fetchTMDBSearch(query) {
  const params = new URLSearchParams({ language: 'en-US', page: '1', query })
  if (!TMDB_TOKEN && TMDB_API_KEY) params.set('api_key', TMDB_API_KEY)

  const url = `https://api.themoviedb.org/3/search/movie?${params}`
  console.log('[Search] query:', query)
  console.log('[Search] URL:', url)

  return fetch(url, { headers: buildHeaders() })
    .then(res => {
      if (!res.ok) throw new Error(`TMDB search ${res.status}`)
      return res.json()
    })
    .then(json => {
      console.log('[Search] results count:', json.results?.length ?? 0, json.results)
      return json.results || []
    })
    .catch(err => { console.error('[Search] error:', err); return [] })
}

/**
 * Kick off fetches for all Home-tab endpoints immediately when this module
 * is imported — before React even starts rendering TitleCards.
 * Results land in cache, so the first render finds them instantly.
 */
export const HOME_ENDPOINTS   = ['now_playing', 'top_rated', 'popular', 'upcoming']
export const TV_ENDPOINTS     = ['tv/popular', 'tv/top_rated', 'tv/on_the_air', 'tv/airing_today']
export const MOVIE_ENDPOINTS  = ['popular', 'top_rated', 'upcoming', 'now_playing']

export function prefetchEndpoints(endpoints) {
  endpoints.forEach(ep => fetchTMDB(ep))
}

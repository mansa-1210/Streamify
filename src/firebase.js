import { initializeApp, getApps, getApp } from 'firebase/app'
import {
  createUserWithEmailAndPassword,
  getAuth,
  signInWithEmailAndPassword,
  signOut,
  updateProfile
} from 'firebase/auth'
import { firebaseConfig } from './config'

// ── Runtime config audit ──────────────────────────────────────────────────────
const EXPECTED_KEY = 'AIzaSyC3TTUukV4k7TLPeYIjKFfwzKGCSU10FkI'
console.log('Firebase Config:', firebaseConfig)
console.log('API Key:', firebaseConfig.apiKey)
console.log('Auth Domain:', firebaseConfig.authDomain)
console.log('Project ID:', firebaseConfig.projectId)

if (firebaseConfig.apiKey !== EXPECTED_KEY) {
  console.error(
    '[firebase] WRONG KEY DETECTED at runtime!\n' +
    '  Using:    ' + firebaseConfig.apiKey + '\n' +
    '  Expected: ' + EXPECTED_KEY + '\n' +
    '  The browser is serving a cached old bundle. Open DevTools → ' +
    'Application → Storage → Clear site data, then hard-reload.'
  )
}
// ─────────────────────────────────────────────────────────────────────────────

const app = getApps().length ? getApp() : initializeApp(firebaseConfig)
const auth = getAuth(app)
const db = null

const formatAuthError = (error) => {
  const code = error?.code || ''

  if (code === 'auth/email-already-in-use') return 'This account already exists. Please sign in instead.'
  if (code === 'auth/invalid-email') return 'Please enter a valid email address.'
  if (code === 'auth/weak-password') return 'Please use a password with at least 6 characters.'
  if (code === 'auth/invalid-credential' || code === 'auth/user-not-found' || code === 'auth/wrong-password') {
    return 'No matching account found. New user? Please sign up.'
  }
  if (code === 'auth/api-key-not-valid') {
    return (
      'Firebase rejected the API key. Key sent: "' + firebaseConfig.apiKey + '". ' +
      'Your browser is loading a stale cached bundle. ' +
      'Open DevTools → Application → Storage → Clear site data → hard-reload.'
    )
  }

  return error?.message || 'Authentication failed. Please try again.'
}

const toProfile = (user) => ({
  username: user.displayName || user.email?.split('@')[0] || 'User',
  email: user.email,
  provider: 'Firebase'
})

const login = async (email, password) => {
  try {
    const credential = await signInWithEmailAndPassword(auth, email, password)
    return toProfile(credential.user)
  } catch (error) {
    throw new Error(formatAuthError(error))
  }
}

const signup = async (name, email, password) => {
  try {
    const credential = await createUserWithEmailAndPassword(auth, email, password)
    await updateProfile(credential.user, { displayName: name })
    return toProfile({ ...credential.user, displayName: name })
  } catch (error) {
    throw new Error(formatAuthError(error))
  }
}

const logout = () => signOut(auth)

export { auth, db, login, signup, logout }

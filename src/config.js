// Firebase project: netflix-clone-ac1d6
// Source: https://console.firebase.google.com → Project Settings → Your apps → Config
const firebaseConfig = {
  apiKey:            import.meta.env.VITE_FIREBASE_API_KEY || import.meta.env.VITE_API_KEY || "AIzaSyC3TTUukV4k7TLPeYIjKFfwzKGCSU10FkI",
  authDomain:        import.meta.env.VITE_FIREBASE_AUTH_DOMAIN || import.meta.env.VITE_AUTH_DOMAIN || "netflix-clone-ac1d6.firebaseapp.com",
  projectId:         import.meta.env.VITE_FIREBASE_PROJECT_ID || import.meta.env.VITE_PROJECT_ID || "netflix-clone-ac1d6",
  storageBucket:     import.meta.env.VITE_FIREBASE_STORAGE_BUCKET || import.meta.env.VITE_STORAGE_BUCKET || "netflix-clone-ac1d6.firebasestorage.app",
  messagingSenderId: import.meta.env.VITE_FIREBASE_MESSAGING_SENDER_ID || import.meta.env.VITE_MESSAGING_SENDER_ID || "180159608687",
  appId:             import.meta.env.VITE_FIREBASE_APP_ID || import.meta.env.VITE_APP_ID || "1:180159608687:web:87e5d921d1dce37ee05a9a",
}

const TMDB_API_KEY = import.meta.env.VITE_TMDB_API_KEY || ''

export { firebaseConfig, TMDB_API_KEY }

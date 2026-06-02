// Firebase project: netflix-clone-ac1d6
// Source: https://console.firebase.google.com → Project Settings → Your apps → Config
const firebaseConfig = {
  apiKey:            "AIzaSyC3TTUukV4k7TLPeYIjKFfwzKGCSU10FkI",
  authDomain:        "netflix-clone-ac1d6.firebaseapp.com",
  projectId:         "netflix-clone-ac1d6",
  storageBucket:     "netflix-clone-ac1d6.firebasestorage.app",
  messagingSenderId: "180159608687",
  appId:             "1:180159608687:web:87e5d921d1dce37ee05a9a",
}

const TMDB_API_KEY = import.meta.env.VITE_TMDB_API_KEY || ''

export { firebaseConfig, TMDB_API_KEY }

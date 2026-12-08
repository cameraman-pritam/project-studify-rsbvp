import { initializeApp, getApps } from "firebase/app"
import {
  getAuth,
  signInWithEmailAndPassword,
  createUserWithEmailAndPassword,
  signInWithPopup,
  GoogleAuthProvider,
  signOut,
  onAuthStateChanged,
} from "firebase/auth"

const firebaseConfig = {
  apiKey: import.meta.env.VITE_FIREBASE_API_KEY || "",
  authDomain: import.meta.env.VITE_FIREBASE_AUTH_DOMAIN || "",
  projectId: import.meta.env.VITE_FIREBASE_PROJECT_ID || "",
  storageBucket: import.meta.env.VITE_FIREBASE_STORAGE_BUCKET || "",
  messagingSenderId: import.meta.env.VITE_FIREBASE_MESSAGING_SENDER_ID || "",
  appId: import.meta.env.VITE_FIREBASE_APP_ID || "",
}

export function isFirebaseConfigured() {
  return Boolean(
    firebaseConfig.apiKey &&
      firebaseConfig.authDomain &&
      firebaseConfig.projectId &&
      firebaseConfig.appId
  )
}

let appInstance = null
let authInstance = null

export function getFirebaseAuth() {
  if (!isFirebaseConfigured()) {
    return null
  }
  if (!appInstance) {
    appInstance = getApps().length > 0 ? getApps()[0] : initializeApp(firebaseConfig)
  }
  if (!authInstance) {
    authInstance = getAuth(appInstance)
  }
  return authInstance
}

function assertAuthReady() {
  const auth = getFirebaseAuth()
  if (!auth) {
    throw new Error(
      "Firebase Authentication is not configured. Set VITE_FIREBASE_* variables in frontend/.env."
    )
  }
  return auth
}

export async function loginWithEmail(email, password) {
  const auth = assertAuthReady()
  const cred = await signInWithEmailAndPassword(auth, email, password)
  return cred.user
}

export async function registerWithEmail(email, password) {
  const auth = assertAuthReady()
  const cred = await createUserWithEmailAndPassword(auth, email, password)
  return cred.user
}

export async function loginWithGoogle() {
  const auth = assertAuthReady()
  const provider = new GoogleAuthProvider()
  const cred = await signInWithPopup(auth, provider)
  return cred.user
}

export async function logoutFirebase() {
  const auth = getFirebaseAuth()
  if (auth) {
    await signOut(auth)
  }
}

export function subscribeAuthState(callback) {
  const auth = getFirebaseAuth()
  if (!auth) {
    callback(null)
    return () => {}
  }
  return onAuthStateChanged(auth, callback)
}

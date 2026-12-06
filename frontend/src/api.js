// All calls to the Spring backend. It is served from the same origin as this app,
// so the browser sends the SESSION cookie by itself; no CORS, no tokens in JavaScript.
import axios from 'axios'

const http = axios.create({
  // axios has its own automatic CSRF handling; it is switched off so that the interceptor
  // below is the single, explicit place where the CSRF header is set.
  withXSRFToken: false,
})

// ---------------------------------------------------------------------------
// CSRF (Spring Security "SPA" mode)
// The backend puts a token in the readable cookie XSRF-TOKEN; every POST/PUT/PATCH/DELETE
// must echo it back in the X-XSRF-TOKEN header, otherwise Spring answers 403.
// The token changes (at login, at logout), so the cookie is read fresh for every request.
// ---------------------------------------------------------------------------
const CSRF_COOKIE = 'XSRF-TOKEN'
const CSRF_HEADER = 'X-XSRF-TOKEN'
const MUTATING_METHODS = ['post', 'put', 'patch', 'delete']

function readCookie(name) {
  const prefix = name + '='
  const cookie = document.cookie.split('; ').find((c) => c.startsWith(prefix))
  return cookie ? decodeURIComponent(cookie.substring(prefix.length)) : null
}

http.interceptors.request.use(async (config) => {
  if (!MUTATING_METHODS.includes(config.method)) {
    return config
  }
  let token = readCookie(CSRF_COOKIE)
  if (!token) {
    // No cookie yet (first visit, or just logged out): any request to the backend makes
    // Spring send a fresh one.
    await http.get('/api/games')
    token = readCookie(CSRF_COOKIE)
  }
  if (token) {
    config.headers.set(CSRF_HEADER, token)
  }
  return config
})

// ---------------------------------------------------------------------------
// Games (public)
// ---------------------------------------------------------------------------

/** GameSummary[]: { id, title, description, accuracy } */
export async function fetchGames() {
  const response = await http.get('/api/games')
  return response.data
}

/** GameSchema: the fields to ask for, the possible outcomes and the model's metrics. 404 if unknown. */
export async function fetchGame(gameId) {
  const response = await http.get(`/api/games/${encodeURIComponent(gameId)}`)
  return response.data
}

/** PlayResponse: { prediction, resultId }. resultId is null for guests (nothing saved). 422 on invalid input. */
export async function playGame(gameId, features) {
  const response = await http.post(`/api/games/${encodeURIComponent(gameId)}/play`, { features })
  return response.data
}

// ---------------------------------------------------------------------------
// Current user
// ---------------------------------------------------------------------------

/** { id, displayName } when logged in, null for guests (the backend answers 401: a normal state, not an error). */
export async function fetchMe() {
  try {
    const response = await http.get('/api/me')
    return response.data
  } catch (error) {
    if (error.response?.status === 401) {
      return null
    }
    throw error
  }
}

/** ResultView[]: the latest 20 results of the logged-in user. 401 for guests. */
export async function fetchMyResults() {
  const response = await http.get('/api/me/results')
  return response.data
}

/** Deletes the account, its results and its sessions. */
export async function deleteMe() {
  await http.delete('/api/me')
}

/** Ends the session. The backend answers with a redirect; the browser follows it and we ignore the page. */
export async function logout() {
  await http.post('/logout')
}

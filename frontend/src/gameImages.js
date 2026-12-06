// Optional background images, matched to games by file name. Nothing to register:
// put e.g. src/assets/games/titanic.jpg in place and the game with id "titanic" uses it
// (on its card in the list and at the top of its page). Games without an image get a plain card.
//
// import.meta.glob is resolved by Vite at build time: the matching files are bundled with
// hashed names under /assets/, and this object maps each file path to its final URL.
const imageUrlsByPath = import.meta.glob('./assets/games/*.{jpg,jpeg,png,webp,avif}', {
  eager: true,
  import: 'default',
})

// "./assets/games/titanic.jpg" -> "titanic"
const imageUrlsByGameId = {}
for (const [path, url] of Object.entries(imageUrlsByPath)) {
  const fileName = path.substring(path.lastIndexOf('/') + 1)
  const gameId = fileName.substring(0, fileName.lastIndexOf('.'))
  imageUrlsByGameId[gameId] = url
}

/** Inline style that sets the game's background image, or no style if it has none. */
export function backgroundStyle(gameId) {
  const url = imageUrlsByGameId[gameId]
  return url ? { backgroundImage: `url("${url}")` } : {}
}

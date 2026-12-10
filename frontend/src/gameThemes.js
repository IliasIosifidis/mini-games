// Optional per-game look: pictures and a font. Nothing here is required: a game without a theme
// uses the app's font, and a game or question without a picture gets a plain card.

// 1. Background pictures bundled by file name. Put e.g. src/assets/games/titanic.jpg in place and
//    the game with id "titanic" uses it. import.meta.glob is resolved by Vite at build time:
//    the files are bundled with hashed names under /assets/, and this maps each path to its URL.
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

// 2. Listed by hand, per game id. Pictures are files under public/<game id>/ (any file name).
//    font:       a font-* class from main.css, used for the whole game page
//    background: the game's card in the list and the backdrop of its page
//    header:     the card with the game's title, at the top of its page
//    result:     the card that shows the prediction
//    fields:     a picture behind one question's card, keyed by the field name in the game's schema
const themes = {
  titanic: {
    font: 'font-petit-formal',
    background: '/titanic/titanic_bg.png',
    header: '/titanic/titanic.jpg',
    result: '/titanic/titanic_fate.webp',
    fields: {
      Pclass: '/titanic/titanic_ticket.avif', // Ticket class
      Sex: '/titanic/titanic_sex.jpg',
      Age: '/titanic/titanic_age.jpg',
      SibSp: '/titanic/titanic_siblings.jpg', // Siblings / spouses aboard
      Parch: '/titanic/titanic_parents_children.jpg', // Parents / children aboard
      Fare: '/titanic/titanic_fare.jpg', // Fare paid
      Embarked: '/titanic/titanic_port.bmp', // Port of embarkation
    },
  },
}

/** The game's font class, or undefined for the app's font. */
export function fontClass(gameId) {
  return themes[gameId]?.font
}

/** URL of the game's background picture, or undefined. */
export function backgroundUrl(gameId) {
  return imageUrlsByGameId[gameId] ?? themes[gameId]?.background
}

/** URL of the picture behind the game's title card, or undefined. */
export function headerImageUrl(gameId) {
  return themes[gameId]?.header
}

/** URL of the picture behind the prediction card, or undefined. */
export function resultImageUrl(gameId) {
  return themes[gameId]?.result
}

/** URL of the picture behind one question of the game, or undefined. */
export function fieldImageUrl(gameId, fieldName) {
  return themes[gameId]?.fields?.[fieldName]
}

/** Inline style that sets the game's background picture, or no style if it has none. */
export function backgroundStyle(gameId) {
  return imageStyle(backgroundUrl(gameId))
}

/** Inline style for any picture URL; no style when there is none. */
export function imageStyle(url) {
  return url ? { backgroundImage: `url("${url}")` } : {}
}

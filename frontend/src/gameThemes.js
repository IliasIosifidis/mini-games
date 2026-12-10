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
//    font:       a font-* class from main.css, used for the whole game page and its card in the list
//    palette:    a palette-* class from main.css that recolours the whole game page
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
  'spaceship-titanic': {
    font: 'font-audiowide',
    palette: 'palette-lime',
    background: '/spaceship_titanic/spaceship_bg.jpg',
    header: '/spaceship_titanic/spaceship_title.jpg',
    result: '/spaceship_titanic/fate.jpg',
    fields: {
      HomePlanet: '/spaceship_titanic/spaceship_planets.bmp', // Home planet
      CryoSleep: '/spaceship_titanic/spaceship_crosleep.webp', // In cryosleep
      Deck: '/spaceship_titanic/spaceship_cabin.bmp', // Cabin deck
      Side: '/spaceship_titanic/spaceship_cabin.bmp', // Cabin side
      Destination: '/spaceship_titanic/spaceship_destination.webp',
      Age: '/spaceship_titanic/spaceship_age.jpg',
      VIP: '/spaceship_titanic/spaceship_vip.png', // VIP service
      RoomService: '/spaceship_titanic/spaceship_service.png', // Room service spend
      FoodCourt: '/spaceship_titanic/spaceship_food.png', // Food court spend
      ShoppingMall: '/spaceship_titanic/spaceship_mail.png', // Shopping mall spend
      Spa: '/spaceship_titanic/spaceship_spa.png', // Spa spend
      VRDeck: '/spaceship_titanic/spaceship_vr.png', // VR deck spend
    },
  },
  got: {
    // Valar Morghulis (Game of Thrones)
    font: 'font-macondo',
    background: '/got/got_bg.webp',
    header: '/got/got_title.png',
    result: '/got/got_fate.png',
    fields: {
      male: '/got/got_male.png',
      house: '/got/got_houses.png',
      culture: '/got/got_colture.png',
      isNoble: '/got/got_noble.png',
      isMarried: '/got/got_married.png',
      popularity: '/got/got_popularity.png',
      numDeadRelations: '/got/got_dead_relatives.png', // Dead relatives
      book1: '/got/got_appear_got.png', // Appears in A Game of Thrones
      book2: '/got/got_clash_of_kings.png', // A Clash of Kings
      book3: '/got/got_storm_of_swords.png', // A Storm of Swords
      book4: '/got/got_feast_for_crows.png', // A Feast for Crows
      book5: '/got/got_dance_with_dragons.png', // A Dance with Dragons
    },
  },
  hogwarts: {
    // The Sorting Hat (Harry Potter)
    font: 'font-medieval',
    background: '/harry_potter/bg.jpg',
    header: '/harry_potter/title.png',
    result: '/harry_potter/fate.jpg',
    fields: {
      bravery: '/harry_potter/bravery.png',
      intelligence: '/harry_potter/intelligence.png',
      loyalty: '/harry_potter/loyalty.png',
      ambition: '/harry_potter/ambition.png',
      creativity: '/harry_potter/creativity.png',
      patience: '/harry_potter/patience.png',
      cunning: '/harry_potter/cunning.png',
      rule_breaking: '/harry_potter/rule_breaking.png',
    },
  },
  mushroom: {
    // Forage or Perish
    background: '/forage_or_perish/bg.jpg',
    header: '/forage_or_perish/title.jpg',
    result: '/forage_or_perish/fate.jpg',
    fields: {
      odor: '/forage_or_perish/odor.jpg',
      'spore-print-color': '/forage_or_perish/spores.jpg',
      'gill-size': '/forage_or_perish/gill_size.jpg',
      'gill-color': '/forage_or_perish/gill_color.jpg',
      'cap-color': '/forage_or_perish/cap_color.jpg',
      bruises: '/forage_or_perish/bruises.jpg', // Bruises when touched
      'ring-type': '/forage_or_perish/ring.jpg',
      population: '/forage_or_perish/population.jpg',
      habitat: '/forage_or_perish/habitat.jpg',
    },
  },
}

/** The game's font class, or undefined for the app's font. */
export function fontClass(gameId) {
  return themes[gameId]?.font
}

/** The game's colour palette class, or undefined for the app's colours. */
export function paletteClass(gameId) {
  return themes[gameId]?.palette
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

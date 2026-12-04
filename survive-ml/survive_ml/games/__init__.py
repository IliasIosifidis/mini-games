"""Game registry. Adding a game = add a module with a GAME and list it here."""
from . import got, hogwarts, mushroom, spaceship_titanic, titanic
from .base import Field, Game

GAMES: dict[str, Game] = {
    g.id: g
    for g in (
        titanic.GAME,
        spaceship_titanic.GAME,
        mushroom.GAME,
        got.GAME,
        hogwarts.GAME,
    )
}

__all__ = ["GAMES", "Game", "Field"]

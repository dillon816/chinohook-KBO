import csv

from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session

from modeles import Base, Artist, Album, Genre, Track, Playlist, InvoiceLine

engine = create_engine("sqlite:///chinook.db")


def lire_csv(nom):
    with open("data/" + nom, encoding="utf-8", newline="") as fichier:
        return list(csv.DictReader(fichier))


def charger():
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        # si la base est deja remplie on ne recharge pas
        nb = session.scalar(select(func.count()).select_from(Artist))
        if nb > 0:
            return

        for ligne in lire_csv("artists.csv"):
            session.add(Artist(artist_id=int(ligne["artist_id"]), name=ligne["name"]))

        for ligne in lire_csv("albums.csv"):
            session.add(Album(
                album_id=int(ligne["album_id"]),
                title=ligne["title"],
                artist_id=int(ligne["artist_id"]),
            ))

        for ligne in lire_csv("genres.csv"):
            session.add(Genre(genre_id=int(ligne["genre_id"]), name=ligne["name"]))

        for ligne in lire_csv("tracks.csv"):
            compositeur = ligne["composer"]
            if compositeur == "":
                compositeur = None
            session.add(Track(
                track_id=int(ligne["track_id"]),
                name=ligne["name"],
                album_id=int(ligne["album_id"]),
                genre_id=int(ligne["genre_id"]),
                composer=compositeur,
                milliseconds=int(ligne["milliseconds"]),
                unit_price=float(ligne["unit_price"]),
            ))

        for ligne in lire_csv("playlists.csv"):
            session.add(Playlist(playlist_id=int(ligne["playlist_id"]), name=ligne["name"]))

        for ligne in lire_csv("invoice_line.csv"):
            session.add(InvoiceLine(
                invoice_line_id=int(ligne["invoice_line_id"]),
                invoice_id=int(ligne["invoice_id"]),
                track_id=int(ligne["track_id"]),
                unit_price=float(ligne["unit_price"]),
                quantity=int(ligne["quantity"]),
            ))

        session.commit()

        # on relie chaque morceau a sa playlist
        for ligne in lire_csv("playlist_track.csv"):
            playlist = session.get(Playlist, int(ligne["playlist_id"]))
            morceau = session.get(Track, int(ligne["track_id"]))
            playlist.tracks.append(morceau)

        session.commit()


if __name__ == "__main__":
    charger()
    print("base chargee")

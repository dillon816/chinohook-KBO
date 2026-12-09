from sqlalchemy import func, select
from sqlalchemy.orm import Session

from charger import charger, engine
from modeles import Artist, Album, Genre, Track, Playlist, InvoiceLine


# 1
def tous_les_artistes(session):
    requete = select(Artist).order_by(Artist.name)
    return session.scalars(requete).all()


# 2
def artistes_en_a(session):
    requete = select(Artist).where(Artist.name.like("A%")).order_by(Artist.name)
    return session.scalars(requete).all()


# 3
def morceaux_les_plus_longs(session):
    requete = (
        select(Track.name, (Track.milliseconds / 60000).label("minutes"))
        .order_by(Track.milliseconds.desc())
        .limit(10)
    )
    return session.execute(requete).all()


# 4
def nb_morceaux_par_genre(session):
    requete = (
        select(Genre.name, func.count(Track.track_id).label("nb"))
        .join(Genre.tracks)
        .group_by(Genre.genre_id)
        .order_by(func.count(Track.track_id).desc())
    )
    return session.execute(requete).all()


# 5
def duree_moyenne(session):
    requete = select(func.avg(Track.milliseconds))
    moyenne = session.scalar(requete)
    return moyenne / 60000


# 6
def albums_de_queen(session):
    requete = (
        select(Album)
        .join(Album.artist)
        .where(Artist.name == "Queen")
    )
    return session.scalars(requete).all()


# 7
def artistes_avec_le_plus_d_albums(session):
    requete = (
        select(Artist.name, func.count(Album.album_id).label("nb"))
        .join(Artist.albums)
        .group_by(Artist.artist_id)
        .order_by(func.count(Album.album_id).desc())
        .limit(10)
    )
    return session.execute(requete).all()


# 8
def albums_les_plus_longs(session):
    requete = (
        select(Album.title, (func.sum(Track.milliseconds) / 60000).label("minutes"))
        .join(Album.tracks)
        .group_by(Album.album_id)
        .order_by(func.sum(Track.milliseconds).desc())
        .limit(5)
    )
    return session.execute(requete).all()


# 9
def nb_morceaux_iron_maiden(session):
    requete = (
        select(func.count(Track.track_id))
        .join(Track.album)
        .join(Album.artist)
        .where(Artist.name == "Iron Maiden")
    )
    return session.scalar(requete)


# 10
def morceaux_brazilian_music(session):
    requete = (
        select(Track)
        .join(Track.playlists)
        .where(Playlist.name == "Brazilian Music")
    )
    return session.scalars(requete).all()


# 11
def genres_qui_rapportent_le_plus(session):
    requete = (
        select(Genre.name, func.sum(InvoiceLine.unit_price * InvoiceLine.quantity).label("revenu"))
        .join(Genre.tracks)
        .join(Track.lignes)
        .group_by(Genre.genre_id)
        .order_by(func.sum(InvoiceLine.unit_price * InvoiceLine.quantity).desc())
        .limit(5)
    )
    return session.execute(requete).all()


# 12
def artistes_qui_rapportent_le_plus(session):
    requete = (
        select(Artist.name, func.sum(InvoiceLine.unit_price * InvoiceLine.quantity).label("revenu"))
        .join(Artist.albums)
        .join(Album.tracks)
        .join(Track.lignes)
        .group_by(Artist.artist_id)
        .order_by(func.sum(InvoiceLine.unit_price * InvoiceLine.quantity).desc())
        .limit(5)
    )
    return session.execute(requete).all()


if __name__ == "__main__":
    charger()

    with Session(engine) as session:
        print("1. Artistes par ordre alphabetique")
        for artiste in tous_les_artistes(session):
            print(artiste.name)

        print()
        print("2. Artistes qui commencent par A")
        for artiste in artistes_en_a(session):
            print(artiste.name)

        print()
        print("3. Les 10 morceaux les plus longs")
        for nom, minutes in morceaux_les_plus_longs(session):
            print(nom, round(minutes, 2), "min")

        print()
        print("4. Nombre de morceaux par genre")
        for genre, nb in nb_morceaux_par_genre(session):
            print(genre, nb)

        print()
        print("5. Duree moyenne d'un morceau")
        print(round(duree_moyenne(session), 2), "min")

        print()
        print("6. Albums de Queen")
        for album in albums_de_queen(session):
            print(album.title)

        print()
        print("7. Les 10 artistes avec le plus d'albums")
        for nom, nb in artistes_avec_le_plus_d_albums(session):
            print(nom, nb)

        print()
        print("8. Les 5 albums les plus longs")
        for titre, minutes in albums_les_plus_longs(session):
            print(titre, round(minutes, 2), "min")

        print()
        print("9. Nombre de morceaux d'Iron Maiden")
        print(nb_morceaux_iron_maiden(session))

        print()
        print("10. Morceaux de la playlist Brazilian Music")
        for morceau in morceaux_brazilian_music(session):
            print(morceau.name)

        print()
        print("11. Les 5 genres qui rapportent le plus")
        for genre, revenu in genres_qui_rapportent_le_plus(session):
            print(genre, round(revenu, 2))

        print()
        print("12. Les 5 artistes qui rapportent le plus")
        for nom, revenu in artistes_qui_rapportent_le_plus(session):
            print(nom, round(revenu, 2))

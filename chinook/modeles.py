from sqlalchemy import Column, ForeignKey, String, Table
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


# table d'association entre playlist et track, pas de colonne en plus
playlist_track = Table(
    "playlist_track", Base.metadata,
    Column("playlist_id", ForeignKey("playlists.playlist_id"), primary_key=True),
    Column("track_id", ForeignKey("tracks.track_id"), primary_key=True),
)


class Artist(Base):
    __tablename__ = "artists"

    artist_id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))

    albums: Mapped[list["Album"]] = relationship(back_populates="artist")


class Album(Base):
    __tablename__ = "albums"

    album_id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(100))
    artist_id: Mapped[int] = mapped_column(ForeignKey("artists.artist_id"))

    artist: Mapped["Artist"] = relationship(back_populates="albums")
    tracks: Mapped[list["Track"]] = relationship(back_populates="album")


class Genre(Base):
    __tablename__ = "genres"

    genre_id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))

    tracks: Mapped[list["Track"]] = relationship(back_populates="genre")


class Track(Base):
    __tablename__ = "tracks"

    track_id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    album_id: Mapped[int] = mapped_column(ForeignKey("albums.album_id"))
    genre_id: Mapped[int] = mapped_column(ForeignKey("genres.genre_id"))
    composer: Mapped[str | None] = mapped_column(String(200))
    milliseconds: Mapped[int]
    unit_price: Mapped[float]

    album: Mapped["Album"] = relationship(back_populates="tracks")
    genre: Mapped["Genre"] = relationship(back_populates="tracks")
    lignes: Mapped[list["InvoiceLine"]] = relationship(back_populates="track")
    playlists: Mapped[list["Playlist"]] = relationship(
        secondary=playlist_track, back_populates="tracks")


class Playlist(Base):
    __tablename__ = "playlists"

    playlist_id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))

    tracks: Mapped[list["Track"]] = relationship(
        secondary=playlist_track, back_populates="playlists")


class InvoiceLine(Base):
    __tablename__ = "invoice_line"

    invoice_line_id: Mapped[int] = mapped_column(primary_key=True)
    invoice_id: Mapped[int]
    track_id: Mapped[int] = mapped_column(ForeignKey("tracks.track_id"))
    unit_price: Mapped[float]
    quantity: Mapped[int]

    track: Mapped["Track"] = relationship(back_populates="lignes")

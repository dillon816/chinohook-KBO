from datetime import date

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Enterprise(Base):
    __tablename__ = "enterprise"

    enterprise_number: Mapped[str] = mapped_column(String(12), primary_key=True)
    status: Mapped[str] = mapped_column(String(2))
    juridical_situation: Mapped[str] = mapped_column(String(3))
    type_of_enterprise: Mapped[str] = mapped_column(String(1))
    juridical_form: Mapped[str | None] = mapped_column(String(3))
    juridical_form_cac: Mapped[str | None] = mapped_column(String(3))
    start_date: Mapped[date]

    establishments: Mapped[list["Establishment"]] = relationship(back_populates="enterprise")
    denominations: Mapped[list["Denomination"]] = relationship(back_populates="enterprise")
    addresses: Mapped[list["Address"]] = relationship(back_populates="enterprise")
    activities: Mapped[list["Activity"]] = relationship(back_populates="enterprise")
    contacts: Mapped[list["Contact"]] = relationship(back_populates="enterprise")


class Establishment(Base):
    __tablename__ = "establishment"

    establishment_number: Mapped[str] = mapped_column(String(13), primary_key=True)
    start_date: Mapped[date]
    enterprise_number: Mapped[str] = mapped_column(ForeignKey("enterprise.enterprise_number"))

    enterprise: Mapped["Enterprise"] = relationship(back_populates="establishments")


# dans les 4 tables suivantes entity_number est le numero d'une entreprise
# ou d'un etablissement, les fichiers n'ont pas de cle donc on ajoute un id

class Denomination(Base):
    __tablename__ = "denomination"

    id: Mapped[int] = mapped_column(primary_key=True)
    entity_number: Mapped[str] = mapped_column(ForeignKey("enterprise.enterprise_number"), index=True)
    language: Mapped[str] = mapped_column(String(1))
    type_of_denomination: Mapped[str] = mapped_column(String(3))
    denomination: Mapped[str] = mapped_column(String(320))

    enterprise: Mapped["Enterprise"] = relationship(back_populates="denominations")


class Address(Base):
    __tablename__ = "address"

    id: Mapped[int] = mapped_column(primary_key=True)
    entity_number: Mapped[str] = mapped_column(ForeignKey("enterprise.enterprise_number"), index=True)
    type_of_address: Mapped[str] = mapped_column(String(4))
    country_nl: Mapped[str | None] = mapped_column(String(100))
    country_fr: Mapped[str | None] = mapped_column(String(100))
    zipcode: Mapped[str | None] = mapped_column(String(20))
    municipality_nl: Mapped[str | None] = mapped_column(String(200))
    municipality_fr: Mapped[str | None] = mapped_column(String(200))
    street_nl: Mapped[str | None] = mapped_column(String(200))
    street_fr: Mapped[str | None] = mapped_column(String(200))
    house_number: Mapped[str | None] = mapped_column(String(22))
    box: Mapped[str | None] = mapped_column(String(20))
    extra_address_info: Mapped[str | None] = mapped_column(String(80))
    date_striking_off: Mapped[date | None]

    enterprise: Mapped["Enterprise"] = relationship(back_populates="addresses")


class Activity(Base):
    __tablename__ = "activity"

    id: Mapped[int] = mapped_column(primary_key=True)
    entity_number: Mapped[str] = mapped_column(ForeignKey("enterprise.enterprise_number"), index=True)
    activity_group: Mapped[str] = mapped_column(String(3))
    nace_version: Mapped[str] = mapped_column(String(4))
    nace_code: Mapped[str] = mapped_column(String(8))
    classification: Mapped[str] = mapped_column(String(4))

    enterprise: Mapped["Enterprise"] = relationship(back_populates="activities")


class Contact(Base):
    __tablename__ = "contact"

    id: Mapped[int] = mapped_column(primary_key=True)
    entity_number: Mapped[str] = mapped_column(ForeignKey("enterprise.enterprise_number"), index=True)
    entity_contact: Mapped[str] = mapped_column(String(3))
    contact_type: Mapped[str] = mapped_column(String(5))
    value: Mapped[str] = mapped_column(String(254))

    enterprise: Mapped["Enterprise"] = relationship(back_populates="contacts")


class Code(Base):
    __tablename__ = "code"

    # un code est unique pour une categorie et une langue
    category: Mapped[str] = mapped_column(String(30), primary_key=True)
    code: Mapped[str] = mapped_column(String(10), primary_key=True)
    language: Mapped[str] = mapped_column(String(2), primary_key=True)
    description: Mapped[str] = mapped_column(String(500))

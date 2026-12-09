import csv
from datetime import datetime

from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session

from modeles import Base, Enterprise, Establishment, Denomination, Address, Activity, Contact, Code

DOSSIER = "data_echantillon/"
TAILLE_LOT = 10000

engine = create_engine("sqlite:///kbo.db")


def lire_date(texte):
    # les dates sont ecrites jour-mois-annee dans les fichiers
    if texte == "":
        return None
    return datetime.strptime(texte, "%d-%m-%Y").date()


def vide(texte):
    if texte == "":
        return None
    return texte


def creer_enterprise(ligne):
    return Enterprise(
        enterprise_number=ligne["EnterpriseNumber"],
        status=ligne["Status"],
        juridical_situation=ligne["JuridicalSituation"],
        type_of_enterprise=ligne["TypeOfEnterprise"],
        juridical_form=vide(ligne["JuridicalForm"]),
        juridical_form_cac=vide(ligne["JuridicalFormCAC"]),
        start_date=lire_date(ligne["StartDate"]),
    )


def creer_establishment(ligne):
    return Establishment(
        establishment_number=ligne["EstablishmentNumber"],
        start_date=lire_date(ligne["StartDate"]),
        enterprise_number=ligne["EnterpriseNumber"],
    )


def creer_denomination(ligne):
    return Denomination(
        entity_number=ligne["EntityNumber"],
        language=ligne["Language"],
        type_of_denomination=ligne["TypeOfDenomination"],
        denomination=ligne["Denomination"],
    )


def creer_address(ligne):
    return Address(
        entity_number=ligne["EntityNumber"],
        type_of_address=ligne["TypeOfAddress"],
        country_nl=vide(ligne["CountryNL"]),
        country_fr=vide(ligne["CountryFR"]),
        zipcode=vide(ligne["Zipcode"]),
        municipality_nl=vide(ligne["MunicipalityNL"]),
        municipality_fr=vide(ligne["MunicipalityFR"]),
        street_nl=vide(ligne["StreetNL"]),
        street_fr=vide(ligne["StreetFR"]),
        house_number=vide(ligne["HouseNumber"]),
        box=vide(ligne["Box"]),
        extra_address_info=vide(ligne["ExtraAddressInfo"]),
        date_striking_off=lire_date(ligne["DateStrikingOff"]),
    )


def creer_activity(ligne):
    return Activity(
        entity_number=ligne["EntityNumber"],
        activity_group=ligne["ActivityGroup"],
        nace_version=ligne["NaceVersion"],
        nace_code=ligne["NaceCode"],
        classification=ligne["Classification"],
    )


def creer_contact(ligne):
    return Contact(
        entity_number=ligne["EntityNumber"],
        entity_contact=ligne["EntityContact"],
        contact_type=ligne["ContactType"],
        value=ligne["Value"],
    )


def creer_code(ligne):
    return Code(
        category=ligne["Category"],
        code=ligne["Code"],
        language=ligne["Language"],
        description=ligne["Description"],
    )


def charger_fichier(session, nom, creer):
    # on ne garde jamais tout le fichier en memoire :
    # on remplit un lot, on l'envoie, on le vide et on recommence
    lot = []
    total = 0
    with open(DOSSIER + nom, encoding="utf-8", newline="") as fichier:
        for ligne in csv.DictReader(fichier):
            lot.append(creer(ligne))
            if len(lot) == TAILLE_LOT:
                session.add_all(lot)
                session.commit()
                total = total + len(lot)
                lot = []

    # le dernier lot n'est pas forcement plein
    session.add_all(lot)
    session.commit()
    total = total + len(lot)
    print(nom, total, "lignes")


def charger():
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        # si la base est deja remplie on ne recharge pas
        nb = session.scalar(select(func.count()).select_from(Enterprise))
        if nb > 0:
            return

        charger_fichier(session, "code.csv", creer_code)
        charger_fichier(session, "enterprise.csv", creer_enterprise)
        charger_fichier(session, "establishment.csv", creer_establishment)
        charger_fichier(session, "denomination.csv", creer_denomination)
        charger_fichier(session, "address.csv", creer_address)
        charger_fichier(session, "contact.csv", creer_contact)
        charger_fichier(session, "activity.csv", creer_activity)


if __name__ == "__main__":
    charger()
    print("base chargee")

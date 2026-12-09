from datetime import date

from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from charger import charger, engine
from modeles import Enterprise, Establishment, Denomination, Address, Activity, Contact, Code


# 1
def entreprises_de_bruxelles(session):
    # langue "1" = francais, type "001" = denomination officielle
    requete = (
        select(Enterprise.enterprise_number, Denomination.denomination)
        .join(Enterprise.addresses)
        .join(Enterprise.denominations)
        .where(
            Address.type_of_address == "REGO",
            Address.municipality_fr == "Bruxelles",
            Denomination.language == "1",
            Denomination.type_of_denomination == "001",
        )
        .order_by(Denomination.denomination)
    )
    return session.execute(requete).all()


# 2
def entreprises_centenaires_sans_telephone(session):
    aujourdhui = date.today()
    limite = date(aujourdhui.year - 100, aujourdhui.month, aujourdhui.day)

    avec_telephone = select(Contact.entity_number).where(Contact.contact_type == "TEL")

    requete = (
        select(Enterprise)
        .where(
            Enterprise.status == "AC",
            Enterprise.start_date < limite,
            Enterprise.enterprise_number.not_in(avec_telephone),
        )
        .order_by(Enterprise.start_date)
    )
    return session.scalars(requete).all()


# 3
def entreprises_avec_le_plus_d_etablissements(session):
    requete = (
        select(Enterprise.enterprise_number, func.count(Establishment.establishment_number).label("nb"))
        .join(Enterprise.establishments)
        .group_by(Enterprise.enterprise_number)
        .order_by(func.count(Establishment.establishment_number).desc())
        .limit(10)
    )
    return session.execute(requete).all()


# 4
def entreprises_actives_par_forme_juridique(session):
    # la forme juridique en toutes lettres est dans la table code
    requete = (
        select(Code.description, func.count(Enterprise.enterprise_number).label("nb"))
        .select_from(Enterprise)
        .join(Code, Code.code == Enterprise.juridical_form)
        .where(
            Code.category == "JuridicalForm",
            Code.language == "FR",
            Enterprise.status == "AC",
        )
        .group_by(Code.description)
        .order_by(func.count(Enterprise.enterprise_number).desc())
    )
    return session.execute(requete).all()


# 5
VERSION_NACE = "2025"


def code_restauration(session):
    # dans la table code la categorie s'ecrit "Nace" + la version : "Nace2025"
    requete = select(Code.code).where(
        Code.category == "Nace" + VERSION_NACE,
        Code.language == "FR",
        Code.description == "Restauration à service complet",
    )
    return session.scalar(requete)


def entreprises_de_restauration(session):
    code = code_restauration(session)

    activites = select(Activity.entity_number).where(
        Activity.nace_version == VERSION_NACE,
        Activity.classification == "MAIN",
        Activity.nace_code == code,
    )

    requete = select(Enterprise).where(Enterprise.enterprise_number.in_(activites))
    return session.scalars(requete).all()


# 6
def plan_exercice_5(session):
    # la meme requete que l'exercice 5, ecrite en SQL pour pouvoir mettre EXPLAIN devant
    requete = text(
        "EXPLAIN QUERY PLAN "
        "SELECT * FROM enterprise WHERE enterprise_number IN ("
        "SELECT entity_number FROM activity "
        "WHERE nace_version = :version AND classification = 'MAIN' AND nace_code = :code)"
    )
    valeurs = {"version": VERSION_NACE, "code": code_restauration(session)}
    return session.execute(requete, valeurs).all()


def comparer_plans(session):
    # on enleve l'index s'il existe deja pour avoir un vrai "avant"
    session.execute(text("DROP INDEX IF EXISTS ix_activity_nace_code"))
    session.commit()
    avant = plan_exercice_5(session)

    session.execute(text("CREATE INDEX ix_activity_nace_code ON activity (nace_code)"))
    session.commit()
    apres = plan_exercice_5(session)

    return avant, apres


if __name__ == "__main__":
    charger()

    with Session(engine) as session:
        print("1. Entreprises dont le siege est a Bruxelles")
        resultat = entreprises_de_bruxelles(session)
        for numero, nom in resultat:
            print(numero, nom)
        print(len(resultat), "entreprises")

        print()
        print("2. Entreprises actives de plus de 100 ans sans telephone")
        resultat = entreprises_centenaires_sans_telephone(session)
        for entreprise in resultat:
            print(entreprise.enterprise_number, entreprise.start_date)
        print(len(resultat), "entreprises")

        print()
        print("3. Les 10 entreprises avec le plus d'etablissements")
        for numero, nb in entreprises_avec_le_plus_d_etablissements(session):
            print(numero, nb)

        print()
        print("4. Nombre d'entreprises actives par forme juridique")
        for forme, nb in entreprises_actives_par_forme_juridique(session):
            print(forme, nb)

        print()
        print("5. Entreprises de restauration a service complet")
        print("code de l'activite :", code_restauration(session))
        resultat = entreprises_de_restauration(session)
        for entreprise in resultat:
            print(entreprise.enterprise_number)
        print(len(resultat), "entreprises")

        print()
        print("6. Plan d'execution de l'exercice 5")
        avant, apres = comparer_plans(session)
        print("avant l'index :")
        for ligne in avant:
            print(ligne)
        print("apres l'index :")
        for ligne in apres:
            print(ligne)

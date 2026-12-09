import csv
import os

# fabrique data_echantillon/ (20 000 entreprises) a partir de l'extrait complet

SOURCE = "data_complet/"
SORTIE = "data_echantillon/"
NB_ENTREPRISES = 20000
PAS = 98  # on garde une entreprise sur 98 pour en avoir de tout le fichier


def lire(nom):
    return open(SOURCE + nom, encoding="utf-8", newline="")


def ecrire(nom):
    return open(SORTIE + nom, "w", encoding="utf-8", newline="")


def copier(nom, colonne, numeros):
    # recopie les lignes dont le numero (dans la colonne donnee) fait partie de l'echantillon
    nb = 0
    with lire(nom) as entree, ecrire(nom) as sortie:
        lecteur = csv.DictReader(entree)
        ecrivain = csv.DictWriter(sortie, lecteur.fieldnames)
        ecrivain.writeheader()
        for ligne in lecteur:
            if ligne[colonne] in numeros:
                ecrivain.writerow(ligne)
                nb = nb + 1
    print(nom, nb, "lignes")


os.makedirs(SORTIE, exist_ok=True)

# 1. les entreprises : une sur 98 jusqu'a en avoir 20 000
entreprises = set()
with lire("enterprise.csv") as entree, ecrire("enterprise.csv") as sortie:
    lecteur = csv.DictReader(entree)
    ecrivain = csv.DictWriter(sortie, lecteur.fieldnames)
    ecrivain.writeheader()
    position = 0
    for ligne in lecteur:
        if position % PAS == 0 and len(entreprises) < NB_ENTREPRISES:
            ecrivain.writerow(ligne)
            entreprises.add(ligne["EnterpriseNumber"])
        position = position + 1
print("enterprise.csv", len(entreprises), "lignes")

# 2. leurs etablissements
copier("establishment.csv", "EnterpriseNumber", entreprises)

# on relit le fichier qu'on vient d'ecrire pour avoir les numeros des etablissements
entites = set(entreprises)
with open(SORTIE + "establishment.csv", encoding="utf-8", newline="") as fichier:
    for ligne in csv.DictReader(fichier):
        entites.add(ligne["EstablishmentNumber"])

# 3. les autres fichiers : les lignes qui parlent de ces entreprises ou de leurs etablissements
copier("denomination.csv", "EntityNumber", entites)
copier("address.csv", "EntityNumber", entites)
copier("contact.csv", "EntityNumber", entites)
copier("activity.csv", "EntityNumber", entites)

# 4. la table des codes est petite, on la garde en entier
with lire("code.csv") as entree, ecrire("code.csv") as sortie:
    sortie.write(entree.read())

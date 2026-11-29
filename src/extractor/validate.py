PLAGES = {
    "puissance_max_w": (100, 800),
    "rendement_pct": (10, 30),
    "voc_v": (20, 70),
    "isc_a": (5, 20),
    "poids_kg": (5, 40),
}

CHAMPS_TEXTE = ["fabricant", "modele"]
CHAMPS_NUMERIQUES = ["puissance_max_w", "rendement_pct", "voc_v", "isc_a",
                     "longueur_mm", "largeur_mm", "poids_kg", "garantie_ans"]
CHAMPS = CHAMPS_TEXTE + CHAMPS_NUMERIQUES





def normaliser_nombre(valeur):
    """Transforme une valeur brute en float et renvoie None si ce n'est pas possible"""
    
    if isinstance(valeur ,(int,float)):
        return float(valeur)
    elif valeur in [None, "", "n/a"]:
        return None
    else:
        valeur = ''.join(character for character in valeur if character.isdigit() or character in ',.-')
        valeur = valeur.replace(',', '.')
        try:
            return float(valeur)
        except ValueError:
            return None





def champs_manquants(spec, champs_requis):
    """Renvoie la liste des champs requis manquants ou vides du dictionnaire
    spec dans l'ordre de champs_requis"""

    return [key for key in champs_requis if spec.get(key) in [None, ''] ]




def normaliser_spec(spec):
    """Renvoie un nouveau dictionnaire sans modifier celui d'entree avec `CHAMPS_TEXTE` sans espaces au début ni à la fin 
    (`None` reste `None`), `CHAMPS_NUMERIQUES` passés dans `normaliser_nombre` , les autres clés (comme `fichier`) : recopiées telles quelles."""

    new_dictionary = {}

    for key, value in spec.items():
        if key in CHAMPS_TEXTE:
            if value is None:
                new_dictionary[key] = None
            else:
                new_dictionary[key] = value.strip()
        elif key in CHAMPS_NUMERIQUES:
            new_dictionary[key] = normaliser_nombre(value)
        else:
            new_dictionary[key] = value
    return new_dictionary


def anomalies(spec):
    """Recoit une spec deja normalise et renvoie la liste des champs de PLAGES dont la valeur est hors de sa plage. Les valeurs None sont ignorees"""

    liste_champs_hors_plage = []

    for key, value in spec.items():
        if key in PLAGES.keys():
            if value is not None:
                mini, maxi = PLAGES[key]
                if not (mini <= value <= maxi):
                    liste_champs_hors_plage.append(key)
        
    return liste_champs_hors_plage


def valeurs_egales(predite, vraie):
    """Permet de tester si le champs predit correspond au champs attendu"""

    if predite is None:
        if vraie is None:
            return True
        else:
            return False
    elif vraie is None:
        return False
    elif (isinstance(vraie ,(int,float)) and isinstance(predite,(int, float))):
        return abs(predite - vraie) <= 0.01
    elif predite.lower() == vraie.lower():
        return True
    else:
        return False


def precision_par_champ(extractions, verites, champs):
    """Renvoie un dictionnaire** `{champ: précision}` avec les precisions d'extraction de chaque champ."""

    bons = {champ: 0 for champ in champs}

    for extraction in extractions:
        extraction = normaliser_spec(extraction)
        for champ in champs:
            if valeurs_egales(extraction.get(champ), verites[extraction['fichier']][champ]):
                bons[champ] += 1
    for key, value in bons.items():
        bons[key] = value/len(extractions)
    return bons
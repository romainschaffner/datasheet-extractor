from copy import deepcopy

import pytest

from extractor import validate

# --- Données d'exemple (fabricants fictifs) ---

# Extraction correcte, mais brute : unités, virgules, séparateur de milliers
HELIOS = {
    "fichier": "helios_he400m.pdf", "fabricant": "Helios Energie", "modele": "HE-400M",
    "puissance_max_w": "400 W", "rendement_pct": "20,5 %", "voc_v": "37.1 V", "isc_a": "13,6 A",
    "longueur_mm": "1 722 mm", "largeur_mm": "1134", "poids_kg": "21,5 kg", "garantie_ans": "25 ans",
}

# Une erreur : voc_v vaut 31.6 (c'est Vmp) au lieu de 38.9. Espaces en trop dans modele.
SOLARNORD = {
    "fichier": "solarnord_sn425.pdf", "fabricant": "SolarNord", "modele": "  SN-425 ",
    "puissance_max_w": 425, "rendement_pct": 21.3, "voc_v": 31.6, "isc_a": 13.9,
    "longueur_mm": 1762, "largeur_mm": 1134, "poids_kg": 21.8, "garantie_ans": 30,
}

# Une erreur : puissance_max_w vaut 4500 au lieu de 450 (un zéro en trop)
SUNWAY = {
    "fichier": "sunway_sw450.pdf", "fabricant": "SunWay", "modele": "SW-450",
    "puissance_max_w": 4500, "rendement_pct": 20.7, "voc_v": 41.4, "isc_a": "13,7",
    "longueur_mm": 2094, "largeur_mm": 1038, "poids_kg": 24.0, "garantie_ans": 15,
}

EXTRACTIONS = [HELIOS, SOLARNORD, SUNWAY]

VERITES = {
    "helios_he400m.pdf": {
        "fabricant": "Helios Energie", "modele": "HE-400M",
        "puissance_max_w": 400, "rendement_pct": 20.5, "voc_v": 37.1, "isc_a": 13.6,
        "longueur_mm": 1722, "largeur_mm": 1134, "poids_kg": 21.5, "garantie_ans": 25,
    },
    "solarnord_sn425.pdf": {
        "fabricant": "SolarNord", "modele": "SN-425",
        "puissance_max_w": 425, "rendement_pct": 21.3, "voc_v": 38.9, "isc_a": 13.9,
        "longueur_mm": 1762, "largeur_mm": 1134, "poids_kg": 21.8, "garantie_ans": 30,
    },
    "sunway_sw450.pdf": {
        "fabricant": "SunWay", "modele": "SW-450",
        "puissance_max_w": 450, "rendement_pct": 20.7, "voc_v": 41.4, "isc_a": 13.7,
        "longueur_mm": 2094, "largeur_mm": 1038, "poids_kg": 24.0, "garantie_ans": 15,
    },
}


# --- normaliser_nombre ---

def test_normaliser_nombre_convertit_un_int_en_float():
    resultat = validate.normaliser_nombre(400)
    assert resultat == 400.0
    assert isinstance(resultat, float)


def test_normaliser_nombre_enleve_les_unites():
    assert validate.normaliser_nombre("400 W") == 400.0
    assert validate.normaliser_nombre("25 ans") == 25.0


def test_normaliser_nombre_accepte_la_virgule_decimale():
    assert validate.normaliser_nombre("20,5 %") == 20.5


def test_normaliser_nombre_enleve_le_separateur_de_milliers():
    assert validate.normaliser_nombre("1 722") == 1722.0
    assert validate.normaliser_nombre("1 134 mm") == 1134.0  # espace insécable des PDF


def test_normaliser_nombre_renvoie_none_si_vide():
    assert validate.normaliser_nombre("") is None
    assert validate.normaliser_nombre(None) is None


def test_normaliser_nombre_renvoie_none_si_texte_sans_chiffre():
    assert validate.normaliser_nombre("n/a") is None
    assert validate.normaliser_nombre("non communiqué") is None


# --- champs_manquants ---

def test_champs_manquants_signale_none_et_absent_dans_l_ordre():
    spec = {"a": 1, "b": None}
    assert validate.champs_manquants(spec, ["a", "c", "b"]) == ["c", "b"]


def test_champs_manquants_ne_signale_pas_zero():
    assert validate.champs_manquants({"a": 0}, ["a"]) == []


# --- normaliser_spec ---

def test_normaliser_spec_nettoie_textes_et_nombres():
    assert validate.normaliser_spec(SOLARNORD)["modele"] == "SN-425"
    assert validate.normaliser_spec(HELIOS)["longueur_mm"] == 1722.0


def test_normaliser_spec_recopie_les_autres_cles():
    assert validate.normaliser_spec(HELIOS)["fichier"] == "helios_he400m.pdf"


def test_normaliser_spec_ne_modifie_pas_l_original():
    original = deepcopy(SOLARNORD)
    resultat = validate.normaliser_spec(original)
    assert resultat is not original
    assert original == SOLARNORD


# --- anomalies ---

def test_anomalies_signale_une_puissance_de_4500_w():
    assert validate.anomalies(validate.normaliser_spec(SUNWAY)) == ["puissance_max_w"]


def test_anomalies_ne_signale_rien_si_tout_est_plausible():
    assert validate.anomalies(validate.normaliser_spec(HELIOS)) == []


def test_anomalies_accepte_les_bornes():
    assert validate.anomalies({"puissance_max_w": 100}) == []
    assert validate.anomalies({"puissance_max_w": 800}) == []


def test_anomalies_ignore_none():
    assert validate.anomalies({"puissance_max_w": None}) == []


# --- valeurs_egales ---

def test_valeurs_egales_tolere_un_petit_ecart():
    assert validate.valeurs_egales(21.305, 21.3)


def test_valeurs_egales_refuse_un_ecart_trop_grand():
    assert not validate.valeurs_egales(21.35, 21.3)


def test_valeurs_egales_ignore_les_majuscules():
    assert validate.valeurs_egales("KERYS SOLAR", "Kerys Solar")


def test_valeurs_egales_refuse_deux_textes_differents():
    assert not validate.valeurs_egales("HE-400M", "SN-425")


def test_valeurs_egales_none_est_egal_seulement_a_none():
    assert validate.valeurs_egales(None, None)
    assert not validate.valeurs_egales(None, 20.0)
    assert not validate.valeurs_egales(20.0, None)


# --- precision_par_champ ---

def test_precision_par_champ_donne_les_valeurs_attendues():
    attendu = {
        "fabricant": 1.0, "modele": 1.0,
        "puissance_max_w": 2 / 3,  # erreur de SunWay
        "rendement_pct": 1.0,
        "voc_v": 2 / 3,            # erreur de SolarNord
        "isc_a": 1.0, "longueur_mm": 1.0, "largeur_mm": 1.0,
        "poids_kg": 1.0, "garantie_ans": 1.0,
    }
    resultat = validate.precision_par_champ(EXTRACTIONS, VERITES, validate.CHAMPS)
    assert resultat == pytest.approx(attendu)

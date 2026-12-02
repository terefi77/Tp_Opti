import pulp

def generer_motifs(largeurs, largeur_rouleau):
    motifs = []

    if len(largeurs) == 5:
        lA, lB, lC, lD, lE = largeurs
        lF = 9999
    else:
        lA, lB, lC, lD, lE, lF = largeurs

    for a in range(largeur_rouleau // lA + 1):
        for b in range(largeur_rouleau // lB + 1):
            for c in range(largeur_rouleau // lC + 1):
                for d in range(largeur_rouleau // lD + 1):
                    for e in range(largeur_rouleau // lE + 1):
                        for f in range(largeur_rouleau // lF + 1):
                            largeur_totale = a*lA + b*lB + c*lC + d*lD + e*lE + f*lF
                            if 0 < largeur_totale <= largeur_rouleau:
                                if len(largeurs) == 5:
                                    motifs.append([a, b, c, d, e])
                                else:
                                    motifs.append([a, b, c, d, e, f])

    return motifs

def extraire_donnees_etudiant(num_etudiant):
    table_fig1 = {0: 245, 1: 283, 2: 255, 3: 271, 4: 292}
    table_fig2 = {
        0: (["A", "B", "C", "D", "E"], [90, 80, 65, 63, 57]),
        1: (["A", "B", "C", "D", "E", "F"], [110, 92, 80, 74, 70, 65]),
        2: (["A", "B", "C", "D", "E"], [110, 100, 80, 65, 45]),
        3: (["A", "B", "C", "D", "E"], [85, 80, 75, 70, 60]),
    }
    table_fig3 = {
        0: [15, 12, 10, 9, 7, 3],
        1: [100, 80, 70, 65, 60, 57],
        2: [15, 14, 13, 16, 14, 13],
    }
    table_fig4 = {
        0: ("rouleau", 20),
        1: ("rouleau", 120),
        2: ("rouleau", 27),
        3: ("chute", 2),
        4: ("chute", 11),
        5: ("chute", 3),
    }
    table_fig5 = {
        0: ["C1", "C3", "C5"],
        1: ["C2", "C3", "C5"],
        2: ["C1", "C4", "C5"],
        3: ["C2", "C4", "C5"],
        4: ["C1", "C3", "C6"],
        5: ["C2", "C3", "C6"],
        6: ["C1", "C4", "C6"],
    }

    type_papier, largeurs = table_fig2[num_etudiant % 4]
    nb_bandes = len(type_papier)
    prix_vente = table_fig3[num_etudiant % 3][:nb_bandes]

    
    return {
        "largeur_rouleau": table_fig1[num_etudiant % 5],
        "type_papier": type_papier,
        "largeurs": largeurs,
        "prix_vente": prix_vente,
        "type_cout": table_fig4[num_etudiant % 6],
        "contraintes": table_fig5[num_etudiant % 7],
    }

def resoudre_decoupe(num_etudiant, libelle, categorie):
    donnees = extraire_donnees_etudiant(num_etudiant)
    largeur_rouleau = donnees["largeur_rouleau"]
    type_papier = donnees["type_papier"]
    largeurs = donnees["largeurs"]
    prix = donnees["prix_vente"]
    mode_cout, valeur_cout = donnees["type_cout"]
    contraintes_actives = donnees["contraintes"]

    motifs = generer_motifs(largeurs, largeur_rouleau)
    nb_motifs = len(motifs)

    prob = pulp.LpProblem(f"Decoupe_Papier_{num_etudiant}", pulp.LpMaximize)

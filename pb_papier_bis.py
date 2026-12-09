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
                            largeur_totale = (
                                a * lA + b * lB + c * lC + d * lD + e * lE + f * lF
                            )
                            if 0 < largeur_totale <= largeur_rouleau:
                                if len(largeurs) == 5:
                                    motifs.append([a, b, c, d, e])
                                else:
                                    motifs.append([a, b, c, d, e, f])

    return motifs


def extraire_donnees_etudiant(num_etudiant):
    #Récupère les paramètres du problème selon le numéro étudiant.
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
    nb_bandes = len(type_papier)

    # 1. Création du problème
    prob = pulp.LpProblem(f"Decoupe_Papier_{num_etudiant}", pulp.LpMaximize)

    # 2. Variables de décision x_j (longueur en m découpée pour chaque motif j)
    variables_x = []
    for j in range(nb_motifs):
        var = prob.add_variable(f"x_{j}", lowBound=0, cat=categorie)
        variables_x.append(var)

    #Fonction objectif : recettes - coûts (avec l'étiquette w)
    termes_objectif = []
    for j in range(nb_motifs):
        motif = motifs[j]
        recette_motif = 0
        largeur_utilisee = 0

        for i in range(nb_bandes):
            recette_motif += prix[i] * motif[i]
            largeur_utilisee += largeurs[i] * motif[i]

        if mode_cout == "rouleau":
            cout_motif = valeur_cout
        else:
            chute_cm = largeur_rouleau - largeur_utilisee
            cout_motif = valeur_cout * (chute_cm / 100.0)

        benefice_motif = recette_motif - cout_motif
        termes_objectif.append(benefice_motif * variables_x[j])

    prob += pulp.lpSum(termes_objectif), "w"

    #Production totale L[i] pour chaque type de bande i
    L = []
    for i in range(nb_bandes):
        termes_bande = []
        for j in range(nb_motifs):
            qte = motifs[j][i]
            if qte > 0:
                termes_bande.append(qte * variables_x[j])
        L.append(pulp.lpSum(termes_bande))

    #Contraintes actives
    commandes_c4 = [200, 150, 215, 180, 150, 100]

    if "C1" in contraintes_actives:
        prob += pulp.lpSum(variables_x) <= 1000, "C1_Longueur_Max_Rouleau"

    if "C2" in contraintes_actives:
        for i in range(nb_bandes):
            nom = type_papier[i]
            prob += L[i] <= 400, f"C2_Production_Max_{nom}"

    if "C3" in contraintes_actives:
        longueur_totale = pulp.lpSum(L)
        for i in range(nb_bandes):
            nom = type_papier[i]
            prob += L[i] <= 0.5 * longueur_totale, f"C3_Proportion_Max_{nom}"

    if "C4" in contraintes_actives:
        for i in range(nb_bandes):
            nom = type_papier[i]
            prob += L[i] >= commandes_c4[i], f"C4_Commande_Min_{nom}"

    if "C5" in contraintes_actives:
        prob += L[0] + L[2] <= 750, "C5_Somme_A_C_Max"

    if "C6" in contraintes_actives:
        prob += L[0] - L[2] >= 100, "C6_Ecart_A_C_Min"

    # résolution
    stats = prob.solve(pulp.COIN_CMD(msg=False, timeLimit=60))

    # Affichage des résultats
    print()
    print("-" * 60)
    print(f"Etudiant {num_etudiant} - variables {libelle}")
    print("-" * 60)
    print(f"Rouleau : {largeur_rouleau} cm")
    print(f"Bandes  : {dict(zip(type_papier, largeurs))}")
    print(f"Prix    : {dict(zip(type_papier, prix))}")
    print(f"Cout    : {valeur_cout} euros par {'m de rouleau' if mode_cout == 'rouleau' else 'm2 de chute'}")
    print(f"Contraintes : {', '.join(contraintes_actives)}")
    print(f"Statut  : {stats.status_str}")

    if pulp.value(prob.objective) is None:
        print("Aucune solution trouvée.")
        return

    if stats.status_str == "Optimal":
        print(f"Benefice optimal : {pulp.value(prob.objective):.2f} euros")
    else:
        print(f"Meilleur benefice trouve (optimalite non prouvee) : {pulp.value(prob.objective):.2f} euros")
    print(f"Rouleau utilise  : {pulp.value(pulp.lpSum(variables_x)):.2f} m")

    print("\nMotifs utilises :")
    for j in range(nb_motifs):
        val = variables_x[j].value()
        if val is not None and val > 1e-5:
            desc = " + ".join(f"{motifs[j][i]}{type_papier[i]}"
                              for i in range(nb_bandes) if motifs[j][i] > 0)
            largeur_motif = sum(motifs[j][i] * largeurs[i] for i in range(nb_bandes))
            chute = largeur_rouleau - largeur_motif
            print(f"  x_{j} = {val:.2f} m  ({desc}, chute {chute} cm)")

    print("\nProduction par bande :")
    for i in range(nb_bandes):
        print(f"  {type_papier[i]} : {pulp.value(L[i]):.2f} m")

if __name__ == "__main__":
    print("Version de PuLP :", pulp.__version__)
    print("Solveurs disponibles :", pulp.listSolvers(onlyAvailable=True))
    compteur = 0
    resultat = generer_motifs([85, 80, 75, 70, 60],292)
    for motif in resultat:
        compteur += 1
        print(f"Motif {compteur} : {motif}")
    # numeros_etudiants = [22214819]
    # for num in numeros_etudiants:
    #     resoudre_decoupe(num, "Continuous", pulp.LpContinuous)
    #     resoudre_decoupe(num, "Integer", pulp.LpInteger)


# Besoins fonctionnels et recette proposée

Les scénarios et les responsabilités sont simulés. Les valeurs de référence proviennent des CSV et du calcul SQL indépendant.

| Interlocuteur | Besoin et règle de calcul | Valeur attendue |
|---|---|---|
| Responsable énergie | Diviser la somme des kWh par le tonnage total. Comparer à la cible pondérée par les tonnes. | Valmont, juillet à novembre 2026, 1 565 kWh/t contre 1 350, soit +15,9 %. |
| Contrôle de gestion | Séparer gains validés et objectifs financiers. | Valmont, mêmes mois, 61 747 € validés sur 68 400 € visés. |
| Direction industrielle | Afficher pays, famille de produits, lignes, capacité nominale et production pour un site. | Valmont produit des panneaux sur 3 lignes. Sa capacité reste de 74 000 t/an quel que soit le filtre de mois. |
| Qualité | Séparer contrôles manquants et non conformes. Calculer la couverture sur les contrôles prévus et la conformité sur les contrôles réalisés. | Valmont, mêmes mois, 411 contrôles sur 420 réalisés, dont 354 conformes. 9 contrôles manquants et 57 non conformes. |
| Environnement | Diviser la masse recyclée par la matière totale incorporée. | Valmont, mêmes mois, 43,4 %. |

## Test à réaliser avec un utilisateur

1. Demander de repérer un site au-dessus de la cible sans indiquer son nom. Chronométrer la recherche et noter les hésitations.
2. Demander d'expliquer la différence entre 97,9 % de couverture et 86,1 % de conformité à Valmont.
3. Revenir aux huit sites et sélectionner la campagne 2025-26. Confirmer un tonnage de 377 950 t et une intensité de 1 228 kWh/t.
4. Si un résultat diffère, consigner le filtre actif, la valeur attendue, l'observation, une capture et l'impact. Désigner un responsable, corriger la règle ou le libellé et rejouer le test avant diffusion.

## Proposition de déploiement

Comparer les cinq vues du projet Power BI aux valeurs de référence après actualisation. Présenter le cas aux référents de deux usines pilotes. Après validation, publier dans un espace de test approuvé, vérifier les droits de lecture, animer le webinaire et recueillir les retours à une semaine. Ne diffuser aucun chiffre comme gain réel.

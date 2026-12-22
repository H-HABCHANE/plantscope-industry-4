# PlantScope | Performance industrielle et isolation

[![Tests](https://github.com/H-HABCHANE/plantscope-industry-4/actions/workflows/ci.yml/badge.svg)](https://github.com/H-HABCHANE/plantscope-industry-4/actions/workflows/ci.yml)

Cas de portfolio de Hicham Habchane réalisé avec assistance IA. Les huit usines, les besoins et les données de décembre 2024 à novembre 2026 sont fictifs. L'étude porte sur 192 observations mensuelles.

**Quelle usine faut-il examiner en premier ?** Sur la campagne 2025-26, le réseau se situe 2,2 % sous sa cible énergétique. À Valmont, le dépassement atteint 5,0 % sur la campagne et 15,9 % de juillet à novembre 2026. Vérifier les relevés des compteurs et les quantités produites avant de chercher une cause opérationnelle.

![Écart mensuel à la cible énergétique pour les huit usines](docs/figures/ecart-cible-usines.png)

## Ce que montrent les données

**L'écart apparaît d'un coup en juillet 2026.** Avant cette date, Valmont reste proche de sa cible de 1 350 kWh/t. De juillet à novembre 2026, sa consommation atteint 1 565 kWh/t.

![Consommation par tonne à Valmont et cible](docs/figures/valmont-consommation.png)

**Les contrôles se dégradent au même moment.** À Valmont, 354 des 411 contrôles réalisés sont conformes de juillet à novembre, soit 86,1 %. Cette coïncidence oriente l'enquête, mais ne prouve pas de lien de cause à effet. Le scénario a été placé volontairement dans les données simulées.

![Conformité des contrôles à Valmont et dans les autres usines](docs/figures/conformite-controles.png)

## Aperçu de la démo

Ces captures viennent de la démo HTML, pas de Power BI Desktop.

| Réseau : consommation par tonne | Valmont, juillet à novembre 2026 |
|---|---|
| ![Vue énergie du réseau](docs/figures/demo-energie.png) | ![Vue énergie de Valmont](docs/figures/demo-valmont.png) |
| **Gains validés et objectif** | **Checklists process à Valmont** |
| ![Vue des gains](docs/figures/demo-gains.png) | ![Vue des contrôles](docs/figures/demo-checklists.png) |

<details>
<summary>Voir les fiches des huit usines</summary>

![Fiches usines](docs/figures/demo-usines.png)

</details>

## Visite en deux minutes

1. Télécharger puis ouvrir [la démo autonome](demo/PlantScope.html) dans un navigateur. Cliquer sur **Examiner Valmont** puis sur **Voir les checklists**.
2. Suivre [le guide illustré](docs/Guide_PlantScope_FR.pdf) ou consulter le [support de webinaire en anglais](docs/PlantScope_Webinar_EN.pptx) et son [aperçu PDF](docs/PlantScope_Webinar_EN.pdf).
3. Consulter les [spécifications et critères de recette](docs/Recette.md), les [mesures DAX](PowerBI/Mesures.dax) et les [contrôles SQL](sql/controle.sql).

## Sources Power BI

Conserver le répertoire PowerBI complet et ouvrir PlantScope.pbip dans Power BI Desktop, puis actualiser les données. Le modèle en étoile est défini dans PlantScope.SemanticModel/model.bim. Les trois requêtes Power Query embarquent les CSV en texte pour éviter les chemins locaux. Chaque page contient des filtres, quatre indicateurs, une courbe, une comparaison entre sites et un tableau. Pour retrouver les chiffres de la démo, sélectionner la campagne 2025-26 sur la page concernée. Les filtres des pages Power BI sont indépendants.

Les 61 fichiers de configuration du rapport et du projet ont été vérifiés avec les schémas JSON publiés par Microsoft. La démo HTML est une implémentation distincte. L'ouverture du projet dans Desktop, le calcul DAX natif, la recette avec des utilisateurs et la publication dans le service restent à réaliser.

Documentation technique Microsoft sur le [format de rapport](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-report) et le [modèle sémantique](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-dataset).

## Reproduction

Depuis la racine du dépôt, avec Python 3.11 ou ultérieur et sa bibliothèque standard.

```bash
python3 src/build.py
python3 -m unittest discover -s tests -v
```

Le premier script vérifie les CSV puis reconstruit les fichiers Power BI et la démo. Le script optionnel src/simulate.py régénère les trois CSV de départ avec une graine fixe. Les supports de formation et le constat sur Valmont décrivent le jeu de données fourni. Les actualiser si le scénario est modifié.

Les tests et la reconstruction s'exécutent aussi sur GitHub Actions à chaque modification. Les figures se régénèrent avec matplotlib, et les captures avec Chrome ou Chromium.

```bash
python3 -m pip install -r requirements-figures.txt
python3 src/figures.py
python3 src/captures.py
```

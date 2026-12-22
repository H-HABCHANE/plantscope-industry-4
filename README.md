# PlantScope | Performance industrielle et isolation

Cas de portfolio de Hicham Habchane réalisé avec assistance IA. Les huit usines, les besoins et les données de décembre 2024 à novembre 2026 sont fictifs. L'étude porte sur 192 observations mensuelles.

**Quelle usine faut-il examiner en premier ?** Sur la campagne 2025-26, le réseau se situe 2,2 % sous sa cible énergétique. À Valmont, le dépassement atteint 5,0 % sur la campagne et 15,9 % de juillet à novembre 2026. Vérifier les relevés des compteurs et les quantités produites avant de chercher une cause opérationnelle.

![Démonstration de la vue énergie](docs/vue-energie.png)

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

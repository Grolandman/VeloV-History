# VeloV-History

GitHub relève l'état des stations Vélo'v environ toutes les 5 minutes, même quand mon ordinateur est éteint.

- `stations.txt` : les stations à suivre, une par ligne. Le total du réseau est toujours relevé.
- `releve.py` : le programme qui fait un relevé.
- `.github/workflows/releves.yml` : la planification.
- `index.html` : la page de consultation.
- `historique-velov.json` et `historique-velov-archive.json` : les relevés faits par le PC avant l'installation, repris par la page à sa première connexion.
- Branche `donnees` : l'historique, un fichier par jour.

## Installation à la main

1. Créer un dépôt **public**.
2. **Add file > Upload files** : déposer `index.html`, `releve.py`, `stations.txt` et `README.md`, puis **Commit changes**.
3. **Add file > Create new file** : saisir le nom `.github/workflows/releves.yml`, coller le contenu du fichier du même nom, puis **Commit changes**.
4. Onglet **Actions > Relevés Vélo'v > Run workflow** pour le premier relevé. Une coche verte signifie que tout fonctionne.
5. Dans la page, section GitHub, saisir `Grolandman/VeloV-History` puis **Connecter**.

## Changer les stations suivies

Modifier `stations.txt` avec le crayon, puis **Commit changes**. Le changement est pris en compte au relevé suivant.

Données : Métropole de Lyon et JCDecaux, Licence Ouverte 2.0.

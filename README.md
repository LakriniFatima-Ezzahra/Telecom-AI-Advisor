# Telecom AI Advisor

Comparateur de forfaits marocains et assistant de recherche documentaire. Les données proviennent de 31 fiches transcrites des trois catalogues inclus. Les prix peuvent avoir changé.

## Démarrer sur Windows

Décompresser le projet. Installer Python 3.11 ou 3.12 avec l’option PATH. Double-cliquer sur TelecomClair.code-workspace pour ouvrir le projet dans VS Code. Dans Terminal > Nouveau terminal, lancer la commande suivante.

    .\Lancer.cmd

Le premier lancement télécharge Streamlit et PyMuPDF. Garder la fenêtre ouverte. Suivre le lien local du terminal. Ctrl+C arrête le serveur.

## Utilisation

Les trois boutons chargent les scénarios de l’énoncé et remettent les filtres à zéro. Saisir par exemple « forfait 25 Go à 100 DH ». Les deux fiches à 99 DH concernent des clientèles différentes. Cliquer sur la source pour retrouver le tarif dans son contexte. Le comparateur permet de choisir plusieurs offres et de les exporter vers Excel au format CSV.

Les critères manuels de service et de clientèle remplacent ceux de la question. Les minimums de volume et de débit se cumulent avec les critères du texte. Le budget exclut les prix inconnus et les frais ponctuels. Les tarifs promotionnels figurent dans les conditions. Les débits sont annoncés, sans mesure sur le terrain. La brochure inwi concerne le grand public. Une réponse vide signifie seulement que les fiches disponibles ne suffisent pas.

## Activer le RAG

Après le premier démarrage, ouvrir un autre terminal dans le même dossier. Installer Ollama depuis https://ollama.com/download puis le démarrer.

    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    ollama pull qwen2.5:3b
    .\.venv\Scripts\python.exe rag.py

La commande rag.py teste les trois scénarios avec le modèle local. Prévoir plusieurs Go et un accès Internet pour les modèles. Activer ensuite « RAG avec Ollama » dans le menu latéral. En cas de problème, le message de secours indique que la sélection locale reste active.

## Organisation et validation

- app.py construit l’interface Streamlit. style.css gère le thème.
- core.py contient les fiches et applique les règles numériques. La recherche française reconnaît des mots-clés et des nombres entiers. Les résultats locaux privilégient une fiche par opérateur. Pour Internet professionnel sans contraintes, la fibre 100 Mb/s est placée en tête par une règle explicite.
- rag.py extrait les pages, crée les segments, calcule les vecteurs MiniLM et interroge ChromaDB. Qwen choisit des références autorisées. Les prix viennent des fiches. Les extraits PDF peuvent contenir plusieurs colonnes mélangées.
- data/ et sources.json contiennent les originaux et leurs empreintes. Toute modification impose une nouvelle vérification des tarifs, pages et empreintes. Les catalogues sont destinés à l’étude locale.
- tests.py contrôle les scénarios et les filtres. Lancer les tests dans le terminal.

    .\.venv\Scripts\python.exe tests.py

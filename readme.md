# WebApp de test d'étiquetage de domaines

## Objectif

Cette application permet de tester l'exactitude des catégories associées à des noms de domaine. L'utilisateur choisit une ou plusieurs catégories qu'il juge pertinentes pour chaque domaine affiché, puis obtient un score basé sur ses réponses. En parallèle, l'application vérifie si chaque domaine est accessible et enregistre cette information dans un fichier de log.

## Utilisation

1. Assurez-vous d'avoir Python installé.
2. Installez les dépendances :
   ```bash
   pip install -r requirements.txt

3. Lancez l'application avec :

streamlit run app.py

Lancer sur l'adresse de la machine :

streamlit run app.py --server.address=0.0.0.0 --server.port=443

assurez vous d'executer cette commande dans le repertoire ou se situe le fichier

4. Suivez les instructions à l'écran pour étiqueter les domaines.

Fichiers

-domains_list_tls.csv : fichier source avec les domaines et leurs catégories.
-domain_status_log.csv : fichier généré qui enregistre si les domaines sont accessibles ou non.
-resultats_test.csv : fichier exportable contenant les réponses de l'utilisateur.

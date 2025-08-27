import pandas as pd
import warnings
warnings.filterwarnings("ignore", category=UserWarning, module="openpyxl")

def transformer_categories(df_source: pd.DataFrame, chemin_excel: str, feuille: str) -> pd.DataFrame:
    """
    Remplace les catégories d'un DataFrame selon une table de correspondance Excel.

    Args:
        df_source (pd.DataFrame): Le DataFrame d'origine contenant les colonnes 'source', 'category', 'domain'.
        chemin_excel (str): Le chemin vers le fichier Excel de correspondance.
        feuille (str): Le nom de la feuille contenant la correspondance (par défaut "tls").

    Returns:
        pd.DataFrame: Un DataFrame filtré avec les catégories transformées.
    """
    # Chargement de la feuille de correspondance
    correspondance = pd.read_excel(chemin_excel, sheet_name=feuille)

    # On ne garde que les lignes avec une destination non nulle
    correspondance = correspondance[correspondance['category_destination'].notna()]

    # Merge avec le DataFrame source sur les catégories d’origine
    df_merged = df_source.merge(
        correspondance[['category_origin', 'category_destination']],
        left_on='category',
        right_on='category_origin',
        how='inner'  # inner permet d'exclure les catégories non trouvées
    )

    # Remplacer la colonne 'category' par la nouvelle
    df_merged['category'] = df_merged['category_destination']

    # On ne garde que les colonnes utiles (et on peut réordonner si besoin)
    df_final = df_merged[['source', 'category', 'domain']]

    return df_final

df_source = pd.read_csv("domains_list_tls.csv")  # ou autre source de DataFrame
chemin_excel = "Bases & categories.xlsx" # Chemin vers le fichier Excel de correspondance
feuille = "tls"  # Nom de la feuille contenant la correspondance

df_transforme = transformer_categories(df_source, chemin_excel, feuille)
df_transforme.to_csv("domains_list_tls_transformed.csv", index=False)  # Sauvegarde du DataFrame transformé

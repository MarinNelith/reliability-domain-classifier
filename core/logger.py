import pandas as pd
import logging
from datetime import datetime
from config import LOG_FILE, ALLOWED_CATEGORIES

def log_user_response(domain: str, selected: list, true_categories: list):
    df = pd.read_csv(LOG_FILE)

    if "user_categories" in df.columns:
        df["user_categories"] = df["user_categories"].astype(str)
    if "valid" in df.columns:
        df["valid"] = df["valid"].astype(object)

    # La validité dépend uniquement de la correspondance des catégories
    valid = (
        true_categories[0] in ALLOWED_CATEGORIES
        and true_categories[0] in selected
    )

    date_now = datetime.now().strftime("%Y-%m-%d %H:%M")

    mask = df["domain"] == domain
    df.loc[mask, "user_categories"] = "|".join(selected)
    df.loc[mask, "valid"] = valid
    df.loc[mask, "date"] = date_now

    df.to_csv(LOG_FILE, index=False)

    logging.info(
        "User labeled domain '%s' with: %s | Ground truth: %s -> %s",
        domain,
        ", ".join(selected),
        ", ".join(true_categories),
        "VALID" if valid else "INVALID"
    )

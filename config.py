# Fichiers
CSV_FILE = "assets/top_1000_categorized_domains.csv"
LOG_FILE = "domain_log.csv"
ERROR_LOG = "errors_log.txt"

# Réglages réseau
TIMEOUT = 2
MIN_DELAY = 0.2
MAX_DELAY = 0.5

# Log application
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("app_debug.log"),
        logging.StreamHandler()
    ]
)

# Liste des catégories autorisées
ALLOWED_CATEGORIES = [
    "adult", "advertising", "audio-video", "available", "blog", "business", "cartoon", "child_abuse",
    "communication", "content", "dating", "doh_filtering", "download", "drugs", "dynamic_dns", "education", "f_b",
    "finance", "forums", "gambling", "gaming", "government", "hacking", "hateful", "illegal_content", "kids",
    "malwares", "military", "news", "phishing", "real_estate", "redirector", "religions", "science", "search_ai",
    "sharing", "shopping", "social_networks", "sports", "technology", "tobacco", "tourism", "update", "violence",
    "vpn", "webmail", "obsolete"
]

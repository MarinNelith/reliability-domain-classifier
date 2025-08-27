import pandas as pd
import os
import logging
import time
import shutil
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
from config import LOG_FILE, ALLOWED_CATEGORIES
from core.domain_checker import check_domain_socket

def archive_log_file():
    if os.path.exists(LOG_FILE):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        archive_name = f"session_log_{timestamp}.csv"
        shutil.move(LOG_FILE, archive_name)
        logging.info("Archived log file: %s", archive_name)

def safe_sample(group, n):
    return group.sample(n=min(len(group), n))

def check_all_domains_parallel(domains: list[str], max_workers: int = 20) -> dict:
    logging.info("Starting domain availability check: %d domains using %d threads", len(domains), max_workers)
    results = {}
    start = time.time()

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(check_domain_socket, domain): domain for domain in domains}
        for i, future in enumerate(as_completed(futures), 1):
            domain, is_available = future.result()
            results[domain] = is_available
            logging.info("Checked %d/%d: %s -> %s", i, len(domains), domain, "ACTIVE" if is_available else "INACTIVE")

    elapsed = time.time() - start
    active_count = sum(results.values())
    logging.info("Availability check completed in %.2f seconds - %d/%d domains active (%.1f%%)",
                 elapsed, active_count, len(domains), (active_count / len(domains) * 100) if domains else 0.0)
    return results

def _log_initial_domains(df_sampled: pd.DataFrame):
    date_now = datetime.now().strftime("%Y-%m-%d %H:%M")
    df_log = df_sampled[["domain", "category", "available"]].copy()
    df_log["date"] = date_now
    df_log["user_categories"] = ""
    df_log["valid"] = ""
    df_log.to_csv(LOG_FILE, index=False)
    logging.info("Initialized session log file with %d entries", len(df_log))

def load_and_prepare_data_from_df(df: pd.DataFrame, sample_size: int):
    logging.info("Starting data preparation (sample size per category = %d)", sample_size)

    df_sampled = (
        df.groupby("category")[["domain", "category"]]
        .apply(lambda g: safe_sample(g, n=sample_size))
        .reset_index(drop=True)
        .drop_duplicates(subset="domain")
    )
    logging.info("Sampled %d unique domains from input dataset", len(df_sampled))

    df_sampled = df_sampled.sample(frac=1).reset_index(drop=True)
    logging.info("Shuffled sampled domain list")

    availability_map = check_all_domains_parallel(df_sampled["domain"].tolist())
    df_sampled["available"] = df_sampled["domain"].map(availability_map)

    _log_initial_domains(df_sampled)

    df_available = df_sampled[df_sampled["available"]][["domain", "category"]].copy()
    available_ratio = len(df_available) / len(df_sampled) * 100 if len(df_sampled) else 0.0

    logging.info("Final available domains: %d/%d (%.1f%%)", len(df_available), len(df_sampled), available_ratio)
    return df_available, available_ratio

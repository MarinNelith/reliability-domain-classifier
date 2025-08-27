import streamlit as st
import pandas as pd
import logging
import os
from config import CSV_FILE, ALLOWED_CATEGORIES, LOG_FILE

st.set_page_config(page_title="Domain Classification Test", layout="wide")
IGNORED_CATEGORIES_FOR_SCORING = {"redirector", "available", "obsolete"}

CATEGORY_ICONS = {
    "adult": "🔞", "advertising": "📢", "audio-video": "🎵", "available": "✅", "blog": "✍️",
    "business": "💼", "cartoon": "🎨", "child_abuse": "🚫", "communication": "💬", "content": "📄",
    "dating": "❤️", "doh_filtering": "🔐", "download": "⬇️", "drugs": "💊", "dynamic_dns": "🌐",
    "education": "📚", "f_b": "📘", "finance": "💰", "forums": "🧵", "gambling": "🎰",
    "gaming": "🎮", "government": "🏛️", "hacking": "💻", "hateful": "❌", "illegal_content": "⚠️",
    "kids": "🧒", "malwares": "🦠", "military": "🎖️", "news": "📰", "phishing": "🎣",
    "real_estate": "🏠", "redirector": "➡️", "religions": "🛐", "science": "🔬", "search_ai": "🤖",
    "sharing": "🔁", "shopping": "🛍️", "social_networks": "👥", "sports": "⚽", "technology": "🧠",
    "tobacco": "🚬", "tourism": "🗺️", "update": "🔄", "violence": "🔪", "vpn": "🛡️", "webmail": "📧",
    "obsolete": "🗑️"
}

@st.cache_data
def load_csv_stats(file_path):
    df_raw = pd.read_csv(file_path)
    df = df_raw[df_raw["category"].isin(ALLOWED_CATEGORIES)]
    total_filtered = len(df)
    category_counts = df["category"].value_counts().sort_index()
    percentages = (category_counts / total_filtered * 100).round(1)
    stats = pd.DataFrame({
        "Category": category_counts.index,
        "Count": category_counts.values,
        "Percentage": percentages.values
    })
    return df, total_filtered, stats

if "domains" not in st.session_state:
    df_full, total_domains, category_stats = load_csv_stats(CSV_FILE)

    st.title("Domain Classification Test")
    st.subheader("📊 Domain Base Statistics")
    st.write(f"Total number of domains in dataset: **{total_domains}**")
    st.dataframe(category_stats)

    sample_size = st.number_input(
        "Select number of domains per category to test:",
        min_value=1,
        max_value=100,
        value=10,
        step=1
    )

    if st.button("Start test"):
        from core.data_loader import load_and_prepare_data_from_df
        df_available, available_ratio = load_and_prepare_data_from_df(df_full, sample_size)
        st.session_state.domains = df_available.to_dict("records")
        st.session_state.available_ratio = available_ratio
        st.session_state.index = 0
        st.session_state.terminated = False
        st.rerun()

else:
    domains = st.session_state.domains
    index = st.session_state.index
    total = len(domains)
    available_ratio = st.session_state.available_ratio

    st.title("Domain Classification Test")

    if index < total and not st.session_state.get("terminated", False):
        current = domains[index]
        domain = current["domain"]
        true_categories = [current["category"]]

        st.write(f"Progress: **{index + 1} / {total}**")
        st.progress((index + 1) / total)
        st.markdown(f"### Domain: [{domain}](http://{domain})")

        search_term = st.text_input("🔍 Filter categories by keyword", "")
        filtered_categories = [cat for cat in sorted(ALLOWED_CATEGORIES) if search_term.lower() in cat.lower()]

        cols = st.columns(4)
        selected = []
        for i, cat in enumerate(filtered_categories):
            label = f"{CATEGORY_ICONS.get(cat, '')} {cat}"
            if cols[i % 4].checkbox(label, key=f"checkbox_{index}_{cat}"):
                selected.append(cat)

        if st.button("Submit my answer"):
            if not selected:
                st.warning("⛔ Please select at least one category before submitting.")
            else:
                from core.logger import log_user_response
                log_user_response(domain, selected, true_categories)
                st.session_state.index += 1
                st.success("✅ Your answer was submitted!")
                st.rerun()

        if st.button("🚪 Stop the test here"):
            st.session_state.terminated = True
            st.rerun()

    else:
        st.header("Final Results")

        if os.path.exists(LOG_FILE):
            df_log = pd.read_csv(LOG_FILE)
            domains_this_session = [d["domain"] for d in domains]

            submitted = df_log["user_categories"].notna() & (df_log["user_categories"].astype(str).str.strip() != "")
            df_log = df_log[df_log["domain"].isin(domains_this_session) & submitted]

            user_categories_str = df_log["user_categories"].astype(str)
            excluded = df_log[
                user_categories_str.str.contains("available|redirector|obsolete", na=False)
            ]
            included = df_log.drop(excluded.index)

            valid_ratio = included["valid"].mean() * 100 if len(included) else 0.0
            scored_ratio = (len(included) / len(df_log) * 100) if len(df_log) else 0.0

            st.metric("Total domains submitted", f"{len(df_log)}")
            st.metric("Excluded from scoring", f"{len(excluded)}")
            st.metric("Valid answers", f"{valid_ratio:.1f}%")
            st.metric("Domains scored", f"{scored_ratio:.1f}%")
            st.metric("Available domains", f"{available_ratio:.1f}%")

            st.caption(f"🗂️ Log file location: `{os.path.abspath(LOG_FILE)}`")

            if st.button("📦 Terminer la session et archiver le log"):
                from core.data_loader import archive_log_file
                archive_log_file()
                st.success("✅ Log file archived.")

        else:
            st.warning("⚠️ No log file found. Nothing to display.")

        if st.button("Restart"):
            st.session_state.clear()
            st.rerun()

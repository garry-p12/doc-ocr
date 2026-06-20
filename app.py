"""Streamlit app for extracting contact-card details into a spreadsheet."""

from __future__ import annotations

import os

os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")

from datetime import datetime, timezone

import streamlit as st

from src.export import to_csv_bytes, to_excel_bytes
from src.extractor import extract_from_upload
from src.parser import COLUMNS, parse_contact_card
from src.storage import CSV_PATH, append_contacts, empty_contacts_df, load_contacts_df, save_contacts_df

st.set_page_config(page_title="Contact Card Extractor", page_icon="🪪", layout="wide")

st.title("Contact Card Extractor")
st.caption(
    "Upload business cards, extract details with free local OCR, "
    "and edit results in a live spreadsheet. "
    f"All rows are saved to `{CSV_PATH}`."
)

if "contacts_df" not in st.session_state:
    st.session_state.contacts_df = load_contacts_df()

uploaded_files = st.file_uploader(
    "Upload contact card images",
    type=["png", "jpg", "jpeg", "webp", "bmp", "tiff"],
    accept_multiple_files=True,
)

col_preview, col_actions = st.columns([2, 1])

with col_preview:
    if uploaded_files:
        st.subheader("Preview")
        preview_cols = st.columns(min(len(uploaded_files), 3))
        for idx, upload in enumerate(uploaded_files[:3]):
            with preview_cols[idx]:
                st.image(upload, caption=upload.name, use_container_width=True)
        if len(uploaded_files) > 3:
            st.info(f"+ {len(uploaded_files) - 3} more file(s) ready to extract.")

with col_actions:
    st.subheader("Actions")
    extract_clicked = st.button(
        "Extract details",
        type="primary",
        disabled=not uploaded_files,
        use_container_width=True,
    )
    if st.button("Clear spreadsheet", use_container_width=True):
        st.session_state.contacts_df = empty_contacts_df()
        save_contacts_df(st.session_state.contacts_df)
        st.rerun()

if extract_clicked and uploaded_files:
    progress = st.progress(0.0, text="Starting extraction...")
    new_rows: list[dict[str, str]] = []
    errors: list[str] = []

    for index, upload in enumerate(uploaded_files):
        progress.progress(
            (index) / len(uploaded_files),
            text=f"Processing {upload.name} ({index + 1}/{len(uploaded_files)})...",
        )
        try:
            upload.seek(0)
            lines = extract_from_upload(upload)
            if not lines:
                errors.append(f"{upload.name}: no text detected.")
                continue

            extracted_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
            card = parse_contact_card(
                lines,
                source_image=upload.name,
                extracted_at=extracted_at,
            )
            new_rows.append(card.to_dict())
        except Exception as exc:  # noqa: BLE001 - show user-friendly OCR failures
            errors.append(f"{upload.name}: {exc}")

    if new_rows:
        st.session_state.contacts_df = append_contacts(new_rows)

    progress.progress(1.0, text="Done.")
    if new_rows:
        st.success(f"Added {len(new_rows)} row(s) to the spreadsheet.")
    if errors:
        for message in errors:
            st.warning(message)

st.subheader("Spreadsheet")
edited_df = st.data_editor(
    st.session_state.contacts_df,
    num_rows="dynamic",
    use_container_width=True,
    column_config={
        "company_name": "Company",
        "contact_name": "Contact Name",
        "mobile": "Mobile",
        "email": "Email",
        "website": "Website",
        "address": "Address",
        "source_image": "Source Image",
        "extracted_at": "Extracted At",
    },
    hide_index=True,
)

st.session_state.contacts_df = edited_df[COLUMNS] if not edited_df.empty else edited_df
save_contacts_df(st.session_state.contacts_df)

download_col1, download_col2, stats_col = st.columns(3)
with download_col1:
    st.download_button(
        "Download CSV",
        data=to_csv_bytes(st.session_state.contacts_df),
        file_name="contact_cards.csv",
        mime="text/csv",
        disabled=st.session_state.contacts_df.empty,
        use_container_width=True,
    )
with download_col2:
    st.download_button(
        "Download Excel",
        data=to_excel_bytes(st.session_state.contacts_df),
        file_name="contact_cards.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        disabled=st.session_state.contacts_df.empty,
        use_container_width=True,
    )
with stats_col:
    st.metric("Rows", len(st.session_state.contacts_df))

with st.expander("How it works"):
    st.markdown(
        """
        1. Upload one or more contact card photos.
        2. Click **Extract details** to run free local OCR (EasyOCR).
        3. Review and edit rows in the spreadsheet (changes save automatically).
        4. Export a copy to CSV or Excel, or open `data/contact_cards.csv` directly.

        Everything runs locally — no paid APIs.
        """
    )

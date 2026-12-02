from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st


TRACKING_STATUSES = [
    "Pending",
    "Dispatched",
    "In Transit (OTR)",
    "Delivered",
    "Return",
    "Exchange",
]

SOURCE_DATASET = Path("data") / "Surin_Automotive_DRL_Demo_Dataset_550_Rows.xlsx"

PRODUCT_ID_CANDIDATES = [
    "Product_ID",
    "Product ID",
    "Unique_Product_ID",
    "Unique Product ID",
    "Item_ID",
    "Item ID",
]
PART_NUMBER_CANDIDATES = [
    "Part_Number",
    "Part Number",
    "Part_No",
    "Part No",
    "PartNo",
    "Part",
]
ORDER_ID_CANDIDATES = [
    "Order_ID", "Order ID", "Customer_Order_ID", "Customer Order ID",
    "Sales_Order_ID", "Sales Order ID", "Order_No", "Order No",
]


def normalize_label(value: str) -> str:
    return "".join(ch for ch in str(value).lower() if ch.isalnum())


def normalize_search(value: object) -> str:
    if pd.isna(value):
        return ""
    return " ".join(str(value).strip().lower().split())


def find_column(columns: list[str], candidates: list[str]) -> Optional[str]:
    normalized = {normalize_label(column): column for column in columns}
    for candidate in candidates:
        found = normalized.get(normalize_label(candidate))
        if found:
            return found
    return None


def tracking_history_path(project_root: Path) -> Path:
    return project_root / "data" / "surin_one" / "product_status_history.csv"


@st.cache_data(show_spinner=False)
def load_product_source(project_root: Path) -> pd.DataFrame:
    dataset_path = project_root / SOURCE_DATASET
    if not dataset_path.exists():
        return pd.DataFrame()
    source = pd.read_excel(dataset_path, sheet_name=0)
    if "Date" in source.columns:
        source["Date"] = pd.to_datetime(source["Date"], errors="coerce")
    return source


def build_tracking_records(source_df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Optional[str]]]:
    records = source_df.copy().reset_index(drop=True)
    product_id_col = find_column(list(records.columns), PRODUCT_ID_CANDIDATES)
    part_number_col = find_column(list(records.columns), PART_NUMBER_CANDIDATES)
    order_id_col = find_column(list(records.columns), ORDER_ID_CANDIDATES)

    records["Source_Row_Number"] = records.index + 1
    records["Order_Line_ID"] = records["Source_Row_Number"].map(lambda value: f"SURIN-LINE-{value:06d}")
    records["Product_ID_Display"] = records[product_id_col].astype(str) if product_id_col else "Unavailable"
    records["Part_Number_Display"] = records[part_number_col].astype(str) if part_number_col else "Unavailable"
    records["Order_ID_Display"] = records[order_id_col].astype(str) if order_id_col else "Unavailable"

    return records, {
        "product_id": product_id_col,
        "part_number": part_number_col,
        "order_id": order_id_col,
        "product_name": "Product_Name" if "Product_Name" in records.columns else None,
        "company": "Company_Name" if "Company_Name" in records.columns else None,
    }


def ensure_history_store(path: Path) -> None:
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(
            columns=[
                "Order_Line_ID", "Previous_Status", "New_Status", "Created_At",
                "Updated_At", "Event_Timestamp", "Updated_By", "Remarks",
            ]
        ).to_csv(path, index=False)


def format_history_timestamp(value: object) -> str:
    if pd.isna(value) or not str(value).strip():
        return ""
    try:
        parsed = datetime.fromisoformat(str(value))
    except ValueError:
        return str(value)
    timezone_label = " IST" if parsed.utcoffset() == timedelta(hours=5, minutes=30) else ""
    return parsed.strftime("%d-%m-%Y %H:%M:%S") + timezone_label


def load_history(path: Path) -> pd.DataFrame:
    ensure_history_store(path)
    history = pd.read_csv(path, dtype=str).fillna("")
    for column in ("Created_At", "Updated_At", "Event_Timestamp", "Updated_By"):
        if column not in history.columns:
            history[column] = ""
    # Keep original timestamp text: legacy entries may be timezone-naive while
    # new entries carry IST. Converting the mixed column would assign a zone to
    # historical records that never stored one.
    return history.sort_values("Updated_At", ascending=True, na_position="last")


def save_status_update(
    path: Path,
    order_line_id: str,
    previous_status: str,
    new_status: str,
    updated_by: str,
    remarks: str,
) -> None:
    if new_status not in TRACKING_STATUSES:
        raise ValueError("Invalid status selected.")

    history = load_history(path)
    timestamp = datetime.now(ZoneInfo("Asia/Kolkata")).isoformat(timespec="seconds")
    update = pd.DataFrame(
        [
            {
                "Order_Line_ID": order_line_id,
                "Previous_Status": previous_status or "Not recorded",
                "New_Status": new_status,
                "Created_At": timestamp,
                "Updated_At": timestamp,
                "Event_Timestamp": timestamp,
                "Updated_By": updated_by,
                "Remarks": remarks.strip(),
            }
        ]
    )
    combined = pd.concat([history, update], ignore_index=True)
    combined.to_csv(path, index=False)


def latest_status(history: pd.DataFrame, order_line_id: str) -> str:
    rows = history[history["Order_Line_ID"] == order_line_id].copy()
    if rows.empty:
        return "Not recorded"
    rows = rows.sort_values("Updated_At", ascending=True, na_position="last")
    status = str(rows.iloc[-1]["New_Status"]).strip()
    return status if status else "Not recorded"


def search_records(records: pd.DataFrame, query: str, search_by: str, columns: dict[str, Optional[str]]) -> pd.DataFrame:
    query_norm = normalize_search(query)
    if records.empty or not query_norm:
        return pd.DataFrame()

    masks = []
    if search_by in {"Any available field", "Order-Line ID"}:
        masks.append(records["Order_Line_ID"].map(normalize_search).str.contains(query_norm, na=False, regex=False))
    if search_by in {"Any available field", "Order ID"} and columns.get("order_id"):
        masks.append(records[columns["order_id"]].map(normalize_search).str.contains(query_norm, na=False, regex=False))
    if search_by in {"Any available field", "Product Name"} and columns.get("product_name"):
        masks.append(records[columns["product_name"]].map(normalize_search).str.contains(query_norm, na=False, regex=False))
    if search_by in {"Any available field", "Customer/Company"} and columns.get("company"):
        masks.append(records[columns["company"]].map(normalize_search).str.contains(query_norm, na=False, regex=False))
    if search_by in {"Any available field", "Product ID"} and columns.get("product_id"):
        masks.append(records[columns["product_id"]].map(normalize_search).str.contains(query_norm, na=False, regex=False))
    if search_by in {"Any available field", "Part Number"} and columns.get("part_number"):
        masks.append(records[columns["part_number"]].map(normalize_search).str.contains(query_norm, na=False, regex=False))

    if not masks:
        return pd.DataFrame()
    mask = masks[0]
    for next_mask in masks[1:]:
        mask = mask | next_mask
    return records.loc[mask].copy()


def display_value(row: pd.Series, column: Optional[str], unavailable: str = "Unavailable in current dataset") -> object:
    if not column or column not in row.index:
        return unavailable
    value = row.get(column)
    if pd.isna(value) or str(value).strip() == "":
        return "Unavailable"
    if isinstance(value, pd.Timestamp):
        return value.strftime("%Y-%m-%d")
    return value


def render_dataset_notice(columns: dict[str, Optional[str]]) -> None:
    missing = []
    if not columns.get("product_id"):
        missing.append("Product ID")
    if not columns.get("part_number"):
        missing.append("Part Number")
    missing.extend(["Order ID", "Dispatch Date", "Expected Delivery Date", "Actual Delivery Date", "Tracking Reference", "Tracking Status"])

    if missing:
        st.info(
            "The provided Excel dataset does not contain: "
            + ", ".join(missing)
            + ". Status tracking is therefore stored separately and the original Excel file is not changed."
        )


def render_current_status(status: str, history_path: Path) -> None:
    st.markdown(
        f"""
        <div class="metric-card">
            <span>Current Tracking Status</span>
            <strong>{status}</strong>
            <small>Persistent history: {history_path}</small>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_product_details(row: pd.Series, columns: dict[str, Optional[str]]) -> None:
    st.subheader("Product / Order Details")
    detail_rows = [
        ("Order-Line ID", row.get("Order_Line_ID", "Unavailable")),
        ("Product ID", display_value(row, columns.get("product_id"))),
        ("Part Number", display_value(row, columns.get("part_number"))),
        ("Product Name", display_value(row, "Product_Name")),
        ("Customer/Company", display_value(row, "Company_Name")),
        ("Order ID", display_value(row, columns.get("order_id"))),
        ("Quantity", display_value(row, "Order_Qty_PCS")),
        ("Order Type", display_value(row, "Order_Type")),
        ("Priority", display_value(row, "Priority")),
        ("Dispatch Date", "Unavailable in current dataset"),
        ("Expected Delivery Date", "Unavailable in current dataset"),
        ("Actual Delivery Date", "Unavailable in current dataset"),
        ("Tracking Reference", "Unavailable in current dataset"),
        ("Source Excel Row", row.get("Source_Row_Number", "Unavailable")),
    ]
    details = pd.DataFrame(
        [(field, str(value)) for field, value in detail_rows],
        columns=["Field", "Value"],
    )
    st.dataframe(details, width="stretch", hide_index=True, height=500)


def render_status_update_form(history_path: Path, history: pd.DataFrame, order_line_id: str) -> None:
    current_status = latest_status(history, order_line_id)
    updated_by = st.session_state.get("username", "admin")

    st.subheader("Update Status")
    if not st.session_state.get("authenticated"):
        st.error("Only authenticated users can update product status.")
        return

    default_index = TRACKING_STATUSES.index(current_status) if current_status in TRACKING_STATUSES else 0
    with st.form(f"tracking_update_{order_line_id}", clear_on_submit=True):
        new_status = st.selectbox("New Status", TRACKING_STATUSES, index=default_index)
        remarks = st.text_area("Remarks", placeholder="Optional remarks for this status update")
        submitted = st.form_submit_button("Save Status Update", type="primary")

    if submitted:
        if current_status == new_status:
            st.warning("The selected status is already current. No duplicate history row was recorded.")
            return
        save_status_update(history_path, order_line_id, current_status, new_status, updated_by, remarks)
        st.success(f"Status updated to {new_status}.")
        st.rerun()


def render_status_history(history: pd.DataFrame, order_line_id: str) -> None:
    st.subheader("Status History")
    rows = history[history["Order_Line_ID"] == order_line_id].copy()
    if rows.empty:
        st.warning("No status history recorded yet for this order line.")
        return
    rows = rows.sort_values("Updated_At", ascending=True, na_position="last")
    st.dataframe(
        rows[["Order_Line_ID", "Previous_Status", "New_Status", "Updated_At", "Updated_By", "Remarks"]].assign(
            Updated_At=lambda view: view["Updated_At"].map(format_history_timestamp)
        ),
        width="stretch",
        hide_index=True,
        height=260,
    )


def render_tracking_layout_styles() -> None:
    st.markdown(
        """
        <style>
            [data-testid="stForm"] {
                background: #ffffff;
                border: 1px solid var(--line);
                border-radius: 8px;
                box-shadow: 0 8px 20px rgba(16, 47, 73, 0.055);
                margin-bottom: 1rem;
                padding: 1rem;
            }

            [data-testid="stFormSubmitButton"] button {
                background: var(--blue);
                border: 1px solid var(--blue);
                color: #ffffff;
                margin-top: 1.7rem;
                width: 100%;
            }

            [data-testid="stFormSubmitButton"] button:hover {
                background: #155f92;
                border-color: #155f92;
                color: #ffffff;
            }

            .tracking-page-note {
                color: var(--muted);
                font-size: 0.9rem;
                margin: -0.25rem 0 0.85rem;
            }

            .tracking-status-wrap .metric-card {
                margin-bottom: 1rem;
                min-height: 112px;
            }

            .tracking-status-wrap .metric-card strong {
                color: var(--success);
                font-size: 1.9rem;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_product_tracking(project_root: Path, source_df: pd.DataFrame, render_header) -> None:
    render_header("Product Tracking", "Search product/order lines and maintain authorized status history.")
    render_tracking_layout_styles()

    excel_df = load_product_source(project_root)
    if excel_df.empty:
        excel_df = source_df.copy()
        st.warning("Original Excel file was not found. Product Tracking is using the cleaned dataset fallback.")

    if excel_df.empty:
        st.error("No dataset is available for Product Tracking.")
        return

    records, columns = build_tracking_records(excel_df)
    history_path = tracking_history_path(project_root)
    history = load_history(history_path)

    if records["Order_Line_ID"].duplicated().any():
        st.error("Duplicate order-line identifiers detected. Product Tracking is paused until records are reviewed.")
        return

    render_dataset_notice(columns)

    search_options = ["Any available field", "Order ID", "Order-Line ID", "Product Name", "Customer/Company", "Product ID", "Part Number"]
    with st.form("product_tracking_search_form"):
        search_left, search_mid, search_button = st.columns([1.15, 2.35, 0.9], vertical_alignment="bottom")
        with search_left:
            search_by = st.selectbox("Search By", search_options)
        with search_mid:
            query = st.text_input("Search", placeholder="Example: Counter Weight or SURIN-LINE-000417")
        with search_button:
            submitted_search = st.form_submit_button("Search Product", type="primary")

    query = query.strip()
    # Collapse an exact adjacent repeat retained in the search field on reruns.
    if len(query) % 2 == 0 and query[: len(query) // 2] == query[len(query) // 2 :]:
        query = query[: len(query) // 2]
    if submitted_search and query:
        st.session_state["tracking_active_query"] = query
        st.session_state["tracking_active_search_by"] = search_by

    active_query = st.session_state.get("tracking_active_query", "")
    active_search_by = st.session_state.get("tracking_active_search_by", search_by)

    if active_search_by == "Product ID" and not columns.get("product_id"):
        st.warning("Product ID is not available in the provided Excel dataset.")
        return
    if active_search_by == "Part Number" and not columns.get("part_number"):
        st.warning("Part Number is not available in the provided Excel dataset.")
        return
    if active_search_by == "Order ID" and not columns.get("order_id"):
        st.warning("Order ID is not available in the provided Excel dataset.")
        return

    preview_columns = ["Order_Line_ID", "Date", "Company_Name", "Product_Name", "Order_Qty_PCS", "Order_Type", "Priority"]
    preview_columns = [column for column in preview_columns if column in records.columns]

    if not active_query:
        st.markdown(
            '<p class="tracking-page-note">Enter a product name, customer/company, product ID, part number, or order-line ID, then click Search Product.</p>',
            unsafe_allow_html=True,
        )
        st.dataframe(records[preview_columns].head(20), width="stretch", height=320)
        return

    if submitted_search and not query:
        st.warning("Please enter a search value before clicking Search Product.")
        st.dataframe(records[preview_columns].head(20), width="stretch", height=320)
        return

    matches = search_records(records, active_query, active_search_by, columns)
    if matches.empty:
        st.error("No matching product/order records found.")
        return

    st.success(f"Found {len(matches)} matching record(s).")
    results_col, details_col = st.columns([1.25, 1.75])
    with results_col:
        st.subheader("Search Results")
        st.dataframe(matches[preview_columns], width="stretch", height=330)

    with details_col:
        selected_id = st.selectbox("Select matching record", matches["Order_Line_ID"].tolist())
        selected_row = matches[matches["Order_Line_ID"] == selected_id].iloc[0]
        current_status = latest_status(history, selected_id)

        render_current_status(current_status, history_path)

        detail_tab, update_tab, history_tab = st.tabs(["Details", "Update Status", "History"])
        with detail_tab:
            render_product_details(selected_row, columns)
        with update_tab:
            render_status_update_form(history_path, history, selected_id)
        with history_tab:
            render_status_history(load_history(history_path), selected_id)

from __future__ import annotations

import html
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

PRODUCTION_STAGES = [
    "Cutting", "Rolling", "Bending", "Tacking", "Full Welding", "Dressing",
    "PDI", "RFD", "Quality Inspection Hold", "Product Dispatch",
]

SOURCE_DATASET = Path("data") / "Surin_Automotive_DRL_Demo_Dataset_550_Rows.xlsx"

PRODUCT_ID_CANDIDATES = [
    "Product_ID",
    "Product ID",
    "Product_ID_No",
    "Product Code",
    "Unique_ID",
    "Unique ID",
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
    "Part_Number/Code",
    "Item_Code",
    "Item Code",
]
ORDER_ID_CANDIDATES = [
    "Order_ID", "Order ID", "Customer_Order_ID", "Customer Order ID",
    "Sales_Order_ID", "Sales Order ID", "Order_No", "Order No",
    "Order_Reference", "Order Reference", "Order_Ref", "Order Ref",
    "Order_Number", "Order Number", "PO_Number", "PO Number",
]
PRODUCT_NAME_CANDIDATES = ["Product_Name", "Product Name", "Item_Name", "Item Name", "Description"]
COMPANY_CANDIDATES = ["Company_Name", "Company Name", "Customer", "Customer_Name", "Customer Name"]
DISPATCH_DATE_CANDIDATES = ["Dispatch_Date", "Dispatch Date", "Date_Dispatched", "Date Dispatched"]
EXPECTED_DELIVERY_CANDIDATES = ["Expected_Delivery_Date", "Expected Delivery Date", "ETA", "Estimated_Delivery_Date"]
ACTUAL_DELIVERY_CANDIDATES = ["Actual_Delivery_Date", "Actual Delivery Date", "Delivered_Date", "Delivery_Date"]
TRACKING_REFERENCE_CANDIDATES = ["Tracking_Reference", "Tracking Reference", "Tracking_No", "Tracking Number", "AWB", "Waybill"]
TRACKING_STATUS_CANDIDATES = ["Tracking_Status", "Tracking Status", "Status", "Delivery_Status", "Delivery Status"]
PRODUCTION_STAGE_CANDIDATES = ["Production_Stage", "Production Stage", "Current_Stage", "Current Stage", "Stage", "Current_Location"]

TRACKING_FIELD_SPECS = [
    ("Product ID", "Product_ID"),
    ("Part Number", "Part_Number"),
    ("Order ID / Reference", "Order_ID"),
    ("Dispatch Date", "Dispatch_Date"),
    ("Expected Delivery Date", "Expected_Delivery_Date"),
    ("Actual Delivery Date", "Actual_Delivery_Date"),
    ("Tracking Reference", "Tracking_Reference"),
    ("Current Production Stage", "Production_Stage"),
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


def tracking_metadata_path(project_root: Path) -> Path:
    return project_root / "data" / "surin_one" / "product_tracking_records.csv"


def tracking_metadata_columns() -> list[str]:
    return ["Order_Line_ID", *(field_key for _, field_key in TRACKING_FIELD_SPECS), "Updated_At", "Updated_By"]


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
    product_name_col = find_column(list(records.columns), PRODUCT_NAME_CANDIDATES)
    company_col = find_column(list(records.columns), COMPANY_CANDIDATES)
    dispatch_date_col = find_column(list(records.columns), DISPATCH_DATE_CANDIDATES)
    expected_delivery_col = find_column(list(records.columns), EXPECTED_DELIVERY_CANDIDATES)
    actual_delivery_col = find_column(list(records.columns), ACTUAL_DELIVERY_CANDIDATES)
    tracking_reference_col = find_column(list(records.columns), TRACKING_REFERENCE_CANDIDATES)
    tracking_status_col = find_column(list(records.columns), TRACKING_STATUS_CANDIDATES)
    production_stage_col = find_column(list(records.columns), PRODUCTION_STAGE_CANDIDATES)

    records["Source_Row_Number"] = records.index + 1
    records["Order_Line_ID"] = records["Source_Row_Number"].map(lambda value: f"SURIN-LINE-{value:06d}")
    mapped_columns = {
        "Tracking_Product_ID": product_id_col,
        "Tracking_Part_Number": part_number_col,
        "Tracking_Order_ID": order_id_col,
        "Tracking_Dispatch_Date": dispatch_date_col,
        "Tracking_Expected_Delivery_Date": expected_delivery_col,
        "Tracking_Actual_Delivery_Date": actual_delivery_col,
        "Tracking_Reference_Value": tracking_reference_col,
        "Tracking_Status_Value": tracking_status_col,
        "Tracking_Production_Stage": production_stage_col,
    }
    for canonical, source_column in mapped_columns.items():
        records[canonical] = records[source_column] if source_column else ""

    return records, {
        "product_id": "Tracking_Product_ID",
        "part_number": "Tracking_Part_Number",
        "order_id": "Tracking_Order_ID",
        "product_name": product_name_col,
        "company": company_col,
        "dispatch_date": "Tracking_Dispatch_Date",
        "expected_delivery_date": "Tracking_Expected_Delivery_Date",
        "actual_delivery_date": "Tracking_Actual_Delivery_Date",
        "tracking_reference": "Tracking_Reference_Value",
        "tracking_status": "Tracking_Status_Value",
        "production_stage": "Tracking_Production_Stage",
        "source_columns": {
            "product_id": product_id_col,
            "part_number": part_number_col,
            "order_id": order_id_col,
            "dispatch_date": dispatch_date_col,
            "expected_delivery_date": expected_delivery_col,
            "actual_delivery_date": actual_delivery_col,
            "tracking_reference": tracking_reference_col,
            "tracking_status": tracking_status_col,
            "production_stage": production_stage_col,
        },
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


def load_tracking_metadata(path: Path) -> pd.DataFrame:
    columns = tracking_metadata_columns()
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(columns=columns).to_csv(path, index=False)
    metadata = pd.read_csv(path, dtype=str).fillna("")
    for column in columns:
        if column not in metadata:
            metadata[column] = ""
    return metadata[columns].drop_duplicates("Order_Line_ID", keep="last")


def merge_tracking_metadata(records: pd.DataFrame, metadata: pd.DataFrame) -> pd.DataFrame:
    if records.empty or metadata.empty:
        return records
    values_by_id = metadata.set_index("Order_Line_ID").to_dict(orient="index")
    for row_index, order_line_id in records["Order_Line_ID"].items():
        saved = values_by_id.get(order_line_id, {})
        for _, field_key in TRACKING_FIELD_SPECS:
            value = str(saved.get(field_key, "") or "").strip()
            if value:
                canonical_column = {
                    "Product_ID": "Tracking_Product_ID",
                    "Part_Number": "Tracking_Part_Number",
                    "Order_ID": "Tracking_Order_ID",
                    "Dispatch_Date": "Tracking_Dispatch_Date",
                    "Expected_Delivery_Date": "Tracking_Expected_Delivery_Date",
                    "Actual_Delivery_Date": "Tracking_Actual_Delivery_Date",
                    "Tracking_Reference": "Tracking_Reference_Value",
                    "Production_Stage": "Tracking_Production_Stage",
                }[field_key]
                records.at[row_index, canonical_column] = value
    return records


def save_tracking_metadata(path: Path, order_line_id: str, values: dict[str, str], updated_by: str) -> None:
    metadata = load_tracking_metadata(path)
    product_id = str(values.get("Product_ID", "")).strip().casefold()
    existing_ids = metadata.loc[metadata["Order_Line_ID"] != order_line_id, "Product_ID"].astype(str).str.strip().str.casefold()
    if product_id and existing_ids.eq(product_id).any():
        raise ValueError("That Product ID is already assigned to another source row.")
    timestamp = datetime.now(ZoneInfo("Asia/Kolkata")).isoformat(timespec="seconds")
    row = {column: "" for column in tracking_metadata_columns()}
    row.update({key: str(value).strip() for key, value in values.items() if key in row})
    row.update({"Order_Line_ID": order_line_id, "Updated_At": timestamp, "Updated_By": updated_by})
    metadata = metadata[metadata["Order_Line_ID"] != order_line_id]
    metadata = pd.concat([metadata, pd.DataFrame([row])], ignore_index=True)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_name(f".{path.stem}.tmp{path.suffix}")
    metadata.to_csv(temporary_path, index=False)
    temporary_path.replace(path)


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
    for column in ("Order_Line_ID", "Previous_Status", "New_Status", "Created_At", "Updated_At", "Event_Timestamp", "Updated_By", "Remarks"):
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


def latest_status(history: pd.DataFrame, order_line_id: str, fallback_status: object = "") -> str:
    rows = history[history["Order_Line_ID"] == order_line_id].copy()
    if rows.empty:
        return str(fallback_status).strip() if str(fallback_status).strip() else "Not recorded"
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
    if search_by == "Any available field":
        for key in ("dispatch_date", "expected_delivery_date", "actual_delivery_date", "tracking_reference", "tracking_status", "production_stage"):
            column = columns.get(key)
            if column and column in records:
                masks.append(records[column].map(normalize_search).str.contains(query_norm, na=False, regex=False))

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
    labels = {
        "product_id": "Product ID", "part_number": "Part Number", "order_id": "Order ID / Reference",
        "dispatch_date": "Dispatch Date", "expected_delivery_date": "Expected Delivery Date",
        "actual_delivery_date": "Actual Delivery Date", "tracking_reference": "Tracking Reference",
        "tracking_status": "Tracking Status", "production_stage": "Production Stage",
    }
    missing = [label for key, label in labels.items() if not columns.get("source_columns", {}).get(key)]
    if missing:
        st.caption(
            "ⓘ Not present in the source workbook: " + ", ".join(missing)
            + ". Add available details below; updates are stored separately and do not change the workbook."
        )


def render_current_status(status: str, history_path: Path) -> None:
    safe_status = html.escape(status)
    status_colors = {
        "Delivered": ("#dcfce7", "#166534", "#86efac"),
        "Dispatched": ("#dbeafe", "#1d4ed8", "#93c5fd"),
        "In Transit (OTR)": ("#cffafe", "#0e7490", "#67e8f9"),
        "Pending": ("#fef3c7", "#92400e", "#fcd34d"),
        "Return": ("#fee2e2", "#b91c1c", "#fca5a5"),
        "Exchange": ("#f3e8ff", "#7e22ce", "#d8b4fe"),
    }
    background, foreground, border = status_colors.get(status, ("#f1f5f9", "#334155", "#cbd5e1"))
    st.markdown(
        f"""
        <div style="background:{background};border:1px solid {border};border-radius:12px;padding:1rem 1.1rem;box-shadow:0 5px 14px rgba(16,47,73,.08);">
            <div style="color:{foreground};font-size:.82rem;font-weight:750;text-transform:uppercase;">Current Tracking Status</div>
            <div style="color:{foreground};font-size:1.55rem;font-weight:800;margin-top:.3rem;">{safe_status}</div>
            <div style="color:{foreground};font-size:.8rem;margin-top:.2rem;">Status updates are saved to product history.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_product_details(row: pd.Series, columns: dict[str, Optional[str]]) -> None:
    st.subheader("Product / Order Details")
    detail_rows = [
        ("Source Row Key", row.get("Order_Line_ID", "Unavailable")),
        ("Product ID", display_value(row, columns.get("product_id"))),
        ("Part Number", display_value(row, columns.get("part_number"))),
        ("Product Name", display_value(row, columns.get("product_name"))),
        ("Customer/Company", display_value(row, columns.get("company"))),
        ("Order ID", display_value(row, columns.get("order_id"))),
        ("Quantity", display_value(row, find_column(list(row.index), ["Order_Qty_PCS", "Order Quantity", "Quantity"]))),
        ("Order Type", display_value(row, find_column(list(row.index), ["Order_Type", "Order Type"]))),
        ("Priority", display_value(row, find_column(list(row.index), ["Priority"]))),
        ("Current Production Stage", display_value(row, columns.get("production_stage"))),
        ("Dispatch Date", display_value(row, columns.get("dispatch_date"))),
        ("Expected Delivery Date", display_value(row, columns.get("expected_delivery_date"))),
        ("Actual Delivery Date", display_value(row, columns.get("actual_delivery_date"))),
        ("Tracking Reference", display_value(row, columns.get("tracking_reference"))),
        ("Source Excel Row", row.get("Source_Row_Number", "Unavailable")),
    ]
    details = pd.DataFrame(
        [(field, str(value)) for field, value in detail_rows],
        columns=["Field", "Value"],
    )
    st.dataframe(details, width="stretch", hide_index=True, height=500)


def render_tracking_details_form(path: Path, row: pd.Series, columns: dict[str, Optional[str]]) -> None:
    if not st.session_state.get("authenticated"):
        st.error("Only authenticated users can update product tracking details.")
        return

    updated_by = st.session_state.get("username", "User")
    field_to_column = {
        "Product_ID": "product_id", "Part_Number": "part_number", "Order_ID": "order_id",
        "Dispatch_Date": "dispatch_date", "Expected_Delivery_Date": "expected_delivery_date",
        "Actual_Delivery_Date": "actual_delivery_date", "Tracking_Reference": "tracking_reference",
        "Production_Stage": "production_stage",
    }
    st.subheader("Tracking & Dispatch Details")
    st.caption("Fields missing from the workbook can be entered here. Changes are stored in the separate tracking database.")
    with st.form(f"tracking_details_{row['Order_Line_ID']}"):
        values: dict[str, str] = {}
        input_columns = st.columns(2)
        for index, (label, field_key) in enumerate(TRACKING_FIELD_SPECS):
            canonical_column = columns.get(field_to_column[field_key])
            current_value = display_value(row, canonical_column, "")
            default = "" if current_value in {"Unavailable", "Unavailable in current dataset"} else str(current_value)
            with input_columns[index % 2]:
                if field_key == "Production_Stage":
                    stage_options = ["Not recorded", *PRODUCTION_STAGES]
                    if default and default not in stage_options:
                        stage_options.append(default)
                    stage_index = stage_options.index(default) if default in stage_options else 0
                    values[field_key] = st.selectbox(label, stage_options, index=stage_index, key=f"tracking_field_{field_key}_{row['Order_Line_ID']}")
                else:
                    values[field_key] = st.text_input(label, value=default, key=f"tracking_field_{field_key}_{row['Order_Line_ID']}")
        submitted = st.form_submit_button("Save Tracking Details", type="primary")
    if submitted:
        for field_key in ("Dispatch_Date", "Expected_Delivery_Date", "Actual_Delivery_Date"):
            raw_value = values[field_key].strip()
            if raw_value:
                parsed = pd.to_datetime(raw_value, errors="coerce")
                if pd.isna(parsed):
                    st.error(f"{field_key.replace('_', ' ')} must be a valid date.")
                    return
                values[field_key] = parsed.strftime("%Y-%m-%d")
        if values.get("Production_Stage") == "Not recorded":
            values["Production_Stage"] = ""
        try:
            save_tracking_metadata(path, str(row["Order_Line_ID"]), values, str(updated_by))
        except ValueError as exc:
            st.error(str(exc))
            return
        st.success("Tracking details saved. The source Excel workbook was not changed.")
        st.rerun()


def render_status_update_form(history_path: Path, history: pd.DataFrame, order_line_id: str, fallback_status: object = "") -> None:
    current_status = latest_status(history, order_line_id, fallback_status)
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
            .tracking-page [data-testid="stForm"] {
                background: #fff;
                border: 1px solid #d8e3ea;
                border-radius: 12px;
                box-shadow: 0 5px 16px rgba(16,47,73,.06);
                padding: 1rem;
            }
            .tracking-page-note { color:#526679; font-size:.9rem; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_product_tracking(project_root: Path, source_df: pd.DataFrame, render_header) -> None:
    render_header("Product Tracking", "Search product/order lines and maintain authorized status history.")
    render_tracking_layout_styles()

    excel_df = source_df.copy() if not source_df.empty else load_product_source(project_root)

    if excel_df.empty:
        st.error("No dataset is available for Product Tracking.")
        return

    records, columns = build_tracking_records(excel_df)
    history_path = tracking_history_path(project_root)
    history = load_history(history_path)
    metadata_path = tracking_metadata_path(project_root)
    metadata = load_tracking_metadata(metadata_path)
    records = merge_tracking_metadata(records, metadata)

    if records["Order_Line_ID"].duplicated().any():
        st.error("Duplicate order-line identifiers detected. Product Tracking is paused until records are reviewed.")
        return

    render_dataset_notice(columns)

    search_options = ["Any available field", "Order-Line ID", "Product Name", "Customer/Company", "Product ID", "Part Number", "Order ID"]
    with st.form("product_tracking_search_form"):
        search_left, search_mid, search_button = st.columns([1.15, 2.35, 0.9], vertical_alignment="bottom")
        with search_left:
            search_by = st.selectbox("Search By", search_options)
        with search_mid:
            query = st.text_input("Search", placeholder="Example: Fuel Tank, a product ID, part number, or order reference")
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

    preview_columns = [
        "Order_Line_ID",
        find_column(list(records.columns), ["Date", "Order_Date", "Order Date"]),
        columns.get("product_id"), columns.get("part_number"), columns.get("product_name"),
        columns.get("order_id"), columns.get("company"), "Tracking_Production_Stage",
        "Tracking_Status_Value", find_column(list(records.columns), ["Order_Qty_PCS", "Order Quantity", "Quantity"]),
    ]
    preview_columns = [
        column for column in preview_columns
        if column in records.columns
        and (column == "Order_Line_ID" or records[column].map(normalize_search).ne("").any())
    ]

    if not active_query:
        st.markdown(
            '<p class="tracking-page-note">Search by product name, customer/company, Product ID, Part Number, Order ID/Reference, or source row key. Identification fields are sourced from the active workbook or saved tracking details.</p>',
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
        current_status = latest_status(history, selected_id, selected_row.get("Tracking_Status_Value", ""))

        render_current_status(current_status, history_path)

        detail_tab, update_tab, dispatch_tab, history_tab = st.tabs(["Details", "Update Status", "Tracking Details", "History"])
        with detail_tab:
            render_product_details(selected_row, columns)
        with update_tab:
            render_status_update_form(history_path, history, selected_id, selected_row.get("Tracking_Status_Value", ""))
        with dispatch_tab:
            render_tracking_details_form(metadata_path, selected_row, columns)
        with history_tab:
            render_status_history(load_history(history_path), selected_id)

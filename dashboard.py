# ==============================
# Imports
# ==============================
import pandas as pd
import streamlit as st

from db import get_connection
from dashboard_formatters import (
    prepare_chart_display,
    prepare_kpi_summary_df,
    prepare_latest_invoices,
    prepare_stock_display,
    prepare_top_products,
)
from dashboard_queries import (
    LOW_STOCK_COUNT_SQL,
    PRODUCT_COUNT_SQL,
    STOCK_SQL,
    build_chart_query,
    build_kpi_query,
    build_latest_invoices_query,
    build_top_products_query,
)
from dashboard_sections import (
    render_filter_summary,
    render_header,
    render_kpi_cards,
    render_kpi_download,
    render_low_stock_alert,
    render_sales_and_latest_section,
    render_stock_filters,
    render_stock_summary,
    render_stock_table,
    render_top_filters,
)
from auth import check_login, logout_button

# ==============================
# Page Config
# ==============================
st.set_page_config(
    page_title="Sales Dashboard",
    layout="wide",
)

# ==============================
# Constants
# ==============================
LOW_STOCK_THRESHOLD = 10
INVOICE_COLUMN_OPTIONS = ["เลขบิล", "วันที่", "ลูกค้า", "ยอดรวม", "จ่ายแล้ว", "คงเหลือ", "สถานะ"]
STOCK_COLUMN_OPTIONS = ["รหัสสินค้า", "ชื่อสินค้า", "คงเหลือ", "สถานะสต๊อก"]
STOCK_FILTER_OPTIONS = ["ทั้งหมด", "ใกล้หมด (1-10)", "หมด (=0)"]
STATUS_FILTER_OPTIONS = ["ทั้งหมด", "OPEN", "PARTIAL", "PAID"]

# ==============================
# Styles
# ==============================
def load_css():
    st.markdown(
        """
        <style>
        .kpi-card {
            background-color: #111827;
            padding: 20px;
            border-radius: 12px;
            border: 1px solid #1f2937;
        }

        .kpi-title {
            font-size: 14px;
            color: #9ca3af;
        }

        .kpi-value {
            font-size: 28px;
            font-weight: bold;
            margin-top: 5px;
        }

        .filter-card {
            background-color: #0f172a;
            padding: 18px;
            border-radius: 12px;
            border: 1px solid #1f2937;
            margin-bottom: 12px;
        }

        .summary-card {
            background-color: #0f172a;
            padding: 16px;
            border-radius: 12px;
            border: 1px solid #1f2937;
        }

        .summary-title {
            font-size: 13px;
            color: #9ca3af;
        }

        .summary-value {
            font-size: 24px;
            font-weight: bold;
            margin-top: 4px;
        }

        .kpi-green { color: #22c55e; }
        .kpi-red { color: #ef4444; }
        .kpi-yellow { color: #facc15; }
        .summary-blue { color: #60a5fa; }
        .summary-yellow { color: #facc15; }
        .summary-red { color: #ef4444; }
        </style>
        """,
        unsafe_allow_html=True,
    )

# ==============================
# Row Highlight Helpers
# ==============================
def highlight_status(row):
    status = row.get("สถานะ", "")

    if "OPEN" in str(status):
        return ["background-color: #ffcccc"] * len(row)
    if "PARTIAL" in str(status):
        return ["background-color: #fff3cd"] * len(row)

    return [""] * len(row)


def highlight_low_stock(row):
    status = row.get("สถานะสต๊อก", "")

    if "หมด" in str(status):
        return ["background-color: #f8d7da"] * len(row)
    if "ใกล้หมด" in str(status):
        return ["background-color: #fff3cd"] * len(row)

    return [""] * len(row)


# ==============================
# Filter Helpers
# ==============================
def build_filter_summary(use_date_filter, date_from, date_to, status_filter, search_invoice):
    filter_summary = []

    if use_date_filter:
        if date_from:
            filter_summary.append(f"ตั้งแต่ {date_from}")
        if date_to:
            filter_summary.append(f"ถึง {date_to}")

    if status_filter != "ทั้งหมด":
        filter_summary.append(f"สถานะ: {status_filter}")

    if search_invoice:
        filter_summary.append(f"ค้นหาเลขบิล: {search_invoice}")

    return filter_summary


# ==============================
# Data Loaders
# ==============================
@st.cache_data(ttl=60)
def load_dashboard_data(
    kpi_sql,
    kpi_params,
    product_count_sql,
    latest_invoices_sql,
    latest_params,
    stock_sql,
    chart_sql,
    chart_params,
    low_stock_count_sql,
    top_products_sql,
    top_products_params,
):
    conn = get_connection()

    df_kpi = pd.read_sql(kpi_sql, conn, params=kpi_params)
    df_product_count = pd.read_sql(product_count_sql, conn)
    df_latest = pd.read_sql(latest_invoices_sql, conn, params=latest_params)
    df_stock = pd.read_sql(stock_sql, conn)
    df_chart = pd.read_sql(chart_sql, conn, params=chart_params)
    df_low_stock_count = pd.read_sql(low_stock_count_sql, conn)
    df_top_products = pd.read_sql(top_products_sql, conn, params=top_products_params)

    conn.close()

    return (
        df_kpi,
        df_product_count,
        df_latest,
        df_stock,
        df_chart,
        df_low_stock_count,
        df_top_products,
    )


def get_dashboard_data(date_from, date_to, status_filter):
    kpi_sql, kpi_params = build_kpi_query(date_from, date_to, status_filter)
    latest_invoices_sql, latest_params = build_latest_invoices_query(date_from, date_to, status_filter)
    chart_sql, chart_params = build_chart_query(date_from, date_to, status_filter)
    top_products_sql, top_products_params = build_top_products_query(
        date_from,
        date_to,
        status_filter,
    )

    (
        df_kpi,
        df_product_count,
        df_latest,
        df_stock,
        df_chart,
        df_low_stock_count,
        df_top_products,
    ) = load_dashboard_data(
        kpi_sql,
        kpi_params,
        PRODUCT_COUNT_SQL,
        latest_invoices_sql,
        latest_params,
        STOCK_SQL,
        chart_sql,
        chart_params,
        LOW_STOCK_COUNT_SQL,
        top_products_sql,
        top_products_params,
    )

    return {
        "kpi": df_kpi,
        "product_count": df_product_count,
        "latest": df_latest,
        "stock": df_stock,
        "chart": df_chart,
        "low_stock_count": df_low_stock_count,
        "top_products": df_top_products,
    }


# ==============================
# Main App
# ==============================
def main():
    load_css()
    render_header()

    use_date_filter, date_from, date_to, status_filter, search_invoice = render_top_filters(
        STATUS_FILTER_OPTIONS
    )

    filter_summary = build_filter_summary(
        use_date_filter,
        date_from,
        date_to,
        status_filter,
        search_invoice,
    )
    render_filter_summary(filter_summary)

    data = get_dashboard_data(date_from, date_to, status_filter)

    df_kpi = data["kpi"]
    df_product_count = data["product_count"]
    df_latest = data["latest"]
    df_stock = data["stock"]
    df_chart = data["chart"]
    df_low_stock_count = data["low_stock_count"]
    df_top_products_raw = data["top_products"].copy()
    df_top_products = prepare_top_products(df_top_products_raw)

    render_kpi_cards(df_kpi, df_product_count, df_low_stock_count)

    df_summary = prepare_kpi_summary_df(df_kpi, df_product_count, df_low_stock_count)
    render_kpi_download(df_summary)

    st.markdown("---")
    render_low_stock_alert(df_low_stock_count)

    render_sales_and_latest_section(
        df_chart,
        df_top_products_raw,
        df_top_products,
        df_latest,
        search_invoice,
        prepare_chart_display,
        prepare_latest_invoices,
        highlight_status,
        INVOICE_COLUMN_OPTIONS,
    )

    st.markdown("---")
    st.write("")

    search_product, stock_filter_mode = render_stock_filters(STOCK_FILTER_OPTIONS)

    df_stock_display = prepare_stock_display(
        df_stock,
        search_product,
        stock_filter_mode,
    )

    st.markdown("---")
    render_stock_summary(df_stock_display)

    render_stock_table(
        df_stock_display,
        highlight_low_stock,
        STOCK_COLUMN_OPTIONS,
    )


if __name__ == "__main__":
    if check_login():
        logout_button()
        main()
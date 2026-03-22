# ==============================
# Imports
# ==============================
import pandas as pd

# ==============================
# Constants
# ==============================
LOW_STOCK_THRESHOLD = 10

# ==============================
# Basic Formatters
# ==============================
def format_number(value, digits=2):
    return f"{float(value):,.{digits}f}"


def format_status_badge(status):
    if status == "PAID":
        return "🟢 PAID"
    elif status == "PARTIAL":
        return "🟡 PARTIAL"
    elif status == "OPEN":
        return "🔴 OPEN"
    return status


def get_stock_status(qty):
    if qty <= 0:
        return "🔴 หมด"
    elif qty <= LOW_STOCK_THRESHOLD:
        return "🟡 ใกล้หมด"
    return "🟢 ปกติ"

# ==============================
# Top Products
# ==============================
def prepare_top_products(df_top_products):
    df_top_products = df_top_products.copy()

    if df_top_products.empty:
        return df_top_products

    df_top_products = df_top_products.rename(columns={
        "product_name": "ชื่อสินค้า",
        "total_qty": "จำนวนขายรวม",
        "total_sales": "ยอดขายรวม",
    })

    df_top_products["ยอดขายรวม"] = df_top_products["ยอดขายรวม"].astype(float)
    df_top_products["ยอดขายรวม"] = df_top_products["ยอดขายรวม"].map(format_number)

    return df_top_products

# ==============================
# Latest Invoices
# ==============================
def prepare_latest_invoices(df_latest, search_invoice):
    df_latest_display = df_latest.copy()

    if df_latest_display.empty:
        return df_latest_display

    df_latest_display = df_latest_display.rename(columns={
        "invoice_no": "เลขบิล",
        "invoice_date": "วันที่",
        "customer_id": "ลูกค้า",
        "total_amount": "ยอดรวม",
        "paid_amount": "จ่ายแล้ว",
        "balance_amount": "คงเหลือ",
        "status": "สถานะ",
    })

    for col in ["ยอดรวม", "จ่ายแล้ว", "คงเหลือ"]:
        df_latest_display[col] = df_latest_display[col].astype(float)
        df_latest_display[col] = df_latest_display[col].map(format_number)

    df_latest_display["สถานะ"] = df_latest_display["สถานะ"].apply(format_status_badge)

    if search_invoice:
        df_latest_display = df_latest_display[
            df_latest_display["เลขบิล"].astype(str).str.contains(search_invoice, case=False)
        ]

    return df_latest_display

# ==============================
# Stock
# ==============================
def prepare_stock_display(df_stock, search_product, stock_filter_mode):
    df_stock_display = df_stock.copy()

    if df_stock_display.empty:
        return df_stock_display

    df_stock_display = df_stock_display.rename(columns={
        "id": "รหัสสินค้า",
        "product_name": "ชื่อสินค้า",
        "stock_balance": "คงเหลือ",
    })

    if search_product:
        keyword = str(search_product)
        df_stock_display = df_stock_display[
            df_stock_display["รหัสสินค้า"].astype(str).str.contains(keyword, case=False) |
            df_stock_display["ชื่อสินค้า"].astype(str).str.contains(keyword, case=False)
        ]

    if stock_filter_mode == "ใกล้หมด (1-10)":
        df_stock_display = df_stock_display[
            (df_stock_display["คงเหลือ"].astype(float) > 0) &
            (df_stock_display["คงเหลือ"].astype(float) <= LOW_STOCK_THRESHOLD)
        ]
    elif stock_filter_mode == "หมด (=0)":
        df_stock_display = df_stock_display[
            df_stock_display["คงเหลือ"].astype(float) <= 0
        ]

    df_stock_display["คงเหลือ"] = df_stock_display["คงเหลือ"].astype(float)
    df_stock_display = df_stock_display.sort_values(by="คงเหลือ", ascending=True)

    df_stock_display["สถานะสต๊อก"] = df_stock_display["คงเหลือ"].apply(get_stock_status)

    df_stock_display = df_stock_display[
        ["รหัสสินค้า", "ชื่อสินค้า", "คงเหลือ", "สถานะสต๊อก"]
    ]

    df_stock_display["คงเหลือ"] = df_stock_display["คงเหลือ"].map(lambda x: format_number(x, 0))

    return df_stock_display

# ==============================
# Chart
# ==============================
def prepare_chart_display(df_chart):
    df_chart_display = df_chart.copy()

    if df_chart_display.empty:
        return df_chart_display

    df_chart_display = df_chart_display.rename(columns={
        "invoice_date": "วันที่",
        "total_sales": "ยอดขายรวม",
    })

    df_chart_display["ยอดขายรวม"] = df_chart_display["ยอดขายรวม"].astype(float)
    df_chart_display["ยอดขายรวม"] = df_chart_display["ยอดขายรวม"].map(
        lambda x: format_number(x, 0)
    )

    return df_chart_display

# ==============================
# KPI Summary
# ==============================
def prepare_kpi_summary_df(df_kpi, df_product_count, df_low_stock_count):
    return pd.DataFrame([
        {
            "ยอดขายรวม": df_kpi.loc[0, "total_sales"],
            "รับเงินแล้ว": df_kpi.loc[0, "total_paid"],
            "ค้างชำระ": df_kpi.loc[0, "total_balance"],
            "จำนวนสินค้า": int(df_product_count.loc[0, "product_count"]),
            "สินค้าใกล้หมด": int(df_low_stock_count.loc[0, "low_stock_count"]),
        }
    ])
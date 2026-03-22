# ==============================
# Constants
# ==============================
LOW_STOCK_THRESHOLD = 10

# ==============================
# Invoice Conditions (Shared)
# ==============================
def build_invoice_conditions(date_from=None, date_to=None, status_filter="ทั้งหมด"):
    conditions = []
    params = {}

    if date_from:
        conditions.append("invoice_date >= %(date_from)s")
        params["date_from"] = date_from

    if date_to:
        conditions.append("invoice_date <= %(date_to)s")
        params["date_to"] = date_to

    if status_filter and status_filter != "ทั้งหมด":
        conditions.append("status = %(status_filter)s")
        params["status_filter"] = status_filter

    return conditions, params

# ==============================
# KPI Query
# ==============================
def build_kpi_query(date_from, date_to, status_filter):
    sql = """
    SELECT
        COALESCE(SUM(total_amount), 0) AS total_sales,
        COALESCE(SUM(paid_amount), 0) AS total_paid,
        COALESCE(SUM(balance_amount), 0) AS total_balance
    FROM sales_invoices
    """

    conditions, params = build_invoice_conditions(date_from, date_to, status_filter)

    if conditions:
        sql += " WHERE " + " AND ".join(conditions)

    return sql, params

# ==============================
# Latest Invoices Query
# ==============================
def build_latest_invoices_query(date_from, date_to, status_filter):
    sql = """
    SELECT
        invoice_no,
        invoice_date,
        customer_id,
        total_amount,
        paid_amount,
        balance_amount,
        status
    FROM sales_invoices
    """

    conditions, params = build_invoice_conditions(date_from, date_to, status_filter)

    if conditions:
        sql += " WHERE " + " AND ".join(conditions)

    sql += """
    ORDER BY id DESC
    LIMIT 10;
    """

    return sql, params

# ==============================
# Sales Chart Query
# ==============================
def build_chart_query(date_from, date_to, status_filter):
    sql = """
    SELECT
        invoice_date,
        SUM(total_amount) AS total_sales
    FROM sales_invoices
    """

    conditions, params = build_invoice_conditions(date_from, date_to, status_filter)

    if conditions:
        sql += " WHERE " + " AND ".join(conditions)

    sql += """
    GROUP BY invoice_date
    ORDER BY invoice_date;
    """

    return sql, params

# ==============================
# Static Queries
# ==============================
PRODUCT_COUNT_SQL = """
SELECT COUNT(*) AS product_count
FROM products;
"""

LOW_STOCK_COUNT_SQL = f"""
SELECT COUNT(*) AS low_stock_count
FROM products p
WHERE fn_get_product_balance(p.id) <= {LOW_STOCK_THRESHOLD};
"""

STOCK_SQL = """
SELECT
    p.id,
    p.product_name,
    fn_get_product_balance(p.id) AS stock_balance
FROM products p
ORDER BY p.id;
"""

# ==============================
# Top Products Query (Dynamic)
# ==============================
def build_top_products_query(date_from=None, date_to=None, status_filter="ทั้งหมด"):
    conditions = []
    params = {}

    if date_from:
        conditions.append("si.invoice_date >= %(date_from)s")
        params["date_from"] = date_from

    if date_to:
        conditions.append("si.invoice_date <= %(date_to)s")
        params["date_to"] = date_to

    if status_filter and status_filter != "ทั้งหมด":
        conditions.append("si.status = %(status_filter)s")
        params["status_filter"] = status_filter

    where_sql = ""
    if conditions:
        where_sql = "WHERE " + " AND ".join(conditions)

    sql = f"""
    SELECT
        p.product_name,
        SUM(sii.qty) AS total_qty,
        SUM(sii.line_total) AS total_sales
    FROM sales_invoice_items sii
    JOIN products p ON p.id = sii.product_id
    JOIN sales_invoices si ON si.id = sii.invoice_id
    {where_sql}
    GROUP BY p.product_name
    ORDER BY total_qty DESC
    LIMIT 5;
    """

    return sql, params
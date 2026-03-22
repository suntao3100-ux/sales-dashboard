import streamlit as st
from datetime import datetime

def render_kpi_download(df_summary):
    summary_csv = df_summary.to_csv(index=False).encode("utf-8-sig")

    st.download_button(
        label="📥 ดาวน์โหลดสรุป (KPI)",
        data=summary_csv,
        file_name="kpi_summary.csv",
        mime="text/csv"
    )


def render_stock_summary(df_stock_display):

    if df_stock_display.empty:
        st.info("ไม่มีข้อมูลสต๊อก")
        return

    stock_total = len(df_stock_display)
    stock_low = (df_stock_display["สถานะสต๊อก"].astype(str).str.contains("ใกล้หมด")).sum()
    stock_out = (df_stock_display["สถานะสต๊อก"].astype(str).str.contains("หมด")).sum()

    stock_sum_col1, stock_sum_col2, stock_sum_col3 = st.columns(3)

    with stock_sum_col1:
        st.markdown(f"""
        <div class="summary-card">
            <div class="summary-title">สินค้าทั้งหมด</div>
            <div class="summary-value summary-blue">{stock_total}</div>
        </div>
        """, unsafe_allow_html=True)

    with stock_sum_col2:
        st.markdown(f"""
        <div class="summary-card">
            <div class="summary-title">สินค้าใกล้หมด</div>
            <div class="summary-value summary-yellow">{stock_low}</div>
        </div>
        """, unsafe_allow_html=True)

    with stock_sum_col3:
        st.markdown(f"""
        <div class="summary-card">
            <div class="summary-title">สินค้าหมด</div>
            <div class="summary-value summary-red">{stock_out}</div>
        </div>
        """, unsafe_allow_html=True)

def render_header():
    header_col1, header_col2 = st.columns([3, 1])

    with header_col1:
        st.markdown("""
# Sales Dashboard
ภาพรวมยอดขาย สต๊อกสินค้า และสถานะบิล
""")

    with header_col2:
        st.caption(f"อัปเดตล่าสุด: {datetime.now().strftime('%d/%m/%Y %H:%M')}")


def render_filter_summary(filter_summary):
    if filter_summary:
        st.info(" | ".join(filter_summary))
    else:
        st.info("กำลังแสดงข้อมูลทั้งหมด")


def render_kpi_cards(df_kpi, df_product_count, df_low_stock_count):
    st.subheader("ภาพรวมหลัก")

    if df_kpi.empty:
        st.warning("ไม่มีข้อมูล KPI")
        return

    with st.container():
        col1, col2, col3, col4, col5 = st.columns(5)

        col1.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title">ยอดขายรวม</div>
            <div class="kpi-value">{df_kpi.loc[0, 'total_sales']:,.2f}</div>
        </div>
        """, unsafe_allow_html=True)

        col2.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title">รับเงินแล้ว</div>
            <div class="kpi-value kpi-green">{df_kpi.loc[0, 'total_paid']:,.2f}</div>
        </div>
        """, unsafe_allow_html=True)

        col3.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title">ค้างชำระ</div>
            <div class="kpi-value kpi-red">{df_kpi.loc[0, 'total_balance']:,.2f}</div>
        </div>
        """, unsafe_allow_html=True)

        col4.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title">จำนวนสินค้า</div>
            <div class="kpi-value">{int(df_product_count.loc[0, 'product_count'])}</div>
        </div>
        """, unsafe_allow_html=True)

        col5.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title">สินค้าใกล้หมด</div>
            <div class="kpi-value kpi-yellow">{int(df_low_stock_count.loc[0, 'low_stock_count'])}</div>
        </div>
        """, unsafe_allow_html=True)


def render_low_stock_alert(df_low_stock_count):
    low_stock_count = int(df_low_stock_count.loc[0, "low_stock_count"])

    if low_stock_count > 0:
        st.warning(f"แจ้งเตือน: มีสินค้าใกล้หมด {low_stock_count} รายการ")
    else:
        st.success("สต๊อกโดยรวมอยู่ในเกณฑ์ปกติ")

def render_top_filters(status_filter_options):
    with st.container():
        st.markdown('<div class="filter-card">', unsafe_allow_html=True)
        st.subheader("ตัวกรองข้อมูล")

        top_col1, top_col2 = st.columns(2)

        with top_col1:
            use_date_filter = st.checkbox("เปิดใช้ตัวกรองวันที่", value=False)

        with top_col2:
            status_filter = st.selectbox(
                "สถานะบิล",
                status_filter_options
            )

        if use_date_filter:
            bottom_col1, bottom_col2, bottom_col3 = st.columns([1, 1, 1])

            with bottom_col1:
                date_from = st.date_input("วันที่เริ่ม")

            with bottom_col2:
                date_to = st.date_input("วันที่สิ้นสุด")

            with bottom_col3:
                search_invoice = st.text_input("ค้นหาเลขบิล", key="search_invoice")
        else:
            date_from = None
            date_to = None

            bottom_col1, bottom_col2, bottom_col3 = st.columns([1, 1, 1])
            with bottom_col3:
                search_invoice = st.text_input("ค้นหาเลขบิล", key="search_invoice")

        st.markdown('</div>', unsafe_allow_html=True)

    return use_date_filter, date_from, date_to, status_filter, search_invoice

def render_stock_filters(stock_filter_options):
    st.markdown('<div class="filter-card">', unsafe_allow_html=True)
    st.subheader("ตัวกรองสต๊อกสินค้า")

    search_product = st.text_input("ค้นหาสินค้า", key="search_product")

    stock_filter_mode = st.selectbox(
        "ตัวกรองสต๊อก",
        stock_filter_options,
        key="stock_filter_mode"
    )

    st.markdown('</div>', unsafe_allow_html=True)

    return search_product, stock_filter_mode

def render_sales_and_latest_section(
    df_chart,
    df_top_products_raw,
    df_top_products,
    df_latest,
    search_invoice,
    prepare_chart_display,
    prepare_latest_invoices,
    highlight_status,
    invoice_column_options
):
    left_col, right_col = st.columns([2, 1])

    with left_col:
        st.subheader("ภาพรวมยอดขาย")
        if df_chart.empty:
            st.info("ยังไม่มีข้อมูลยอดขาย")
        else:
            st.bar_chart(df_chart.set_index("invoice_date")["total_sales"])
        st.caption("ยอดขายรวมแยกตามวันที่")

        df_chart_display = prepare_chart_display(df_chart)

        st.dataframe(
            df_chart_display,
            use_container_width=True,
            hide_index=True
        )

        st.write("")
        st.subheader("Top Products")

        if df_top_products.empty:
            st.info("ยังไม่มีข้อมูลสินค้าขายดี")
        else:
            df_top_products_chart = df_top_products_raw.copy()
            df_top_products_chart = df_top_products_chart.rename(columns={
                "product_name": "ชื่อสินค้า",
                "total_sales": "ยอดขายรวม",
            })

            df_top_products_chart["ยอดขายรวม"] = df_top_products_chart["ยอดขายรวม"].astype(float)

            st.bar_chart(
                df_top_products_chart.set_index("ชื่อสินค้า")["ยอดขายรวม"]
            )

            st.dataframe(
                df_top_products,
                use_container_width=True,
                hide_index=True
            )

    with right_col:
        df_latest_display = prepare_latest_invoices(df_latest, search_invoice)

        selected_invoice_columns = st.multiselect(
            "คอลัมน์ที่แสดงในตารางบิลล่าสุด",
            invoice_column_options,
            default=invoice_column_options
        )

        invoice_display_cols = (
            selected_invoice_columns if selected_invoice_columns else invoice_column_options
        )

        if df_latest_display.empty:
            invoice_csv_data = "".encode("utf-8")
        else:
            invoice_csv_data = df_latest_display[invoice_display_cols].to_csv(index=False).encode("utf-8-sig")

        st.subheader("รายการบิลล่าสุด")

        st.download_button(
            label="📥 ดาวน์โหลดบิลล่าสุด (CSV)",
            data=invoice_csv_data,
            file_name="latest_invoices.csv",
            mime="text/csv"
        )

        if df_latest_display.empty:
            st.info("ไม่พบบิลตามเงื่อนไขที่เลือก")
        else:
            st.dataframe(
                df_latest_display[invoice_display_cols].style.apply(highlight_status, axis=1),
                use_container_width=True,
                hide_index=True
            )

def render_stock_table(
    df_stock_display,
    highlight_low_stock,
    stock_column_options
):
    selected_stock_columns = st.multiselect(
        "คอลัมน์ที่แสดงในตารางสต๊อก",
        stock_column_options,
        default=stock_column_options,
        key="selected_stock_columns"
    )

    if not selected_stock_columns:
        st.warning("กรุณาเลือกอย่างน้อย 1 คอลัมน์")

    display_cols = (
        selected_stock_columns
        if selected_stock_columns
        else stock_column_options
    )

    csv_data = df_stock_display[display_cols].to_csv(index=False).encode("utf-8-sig")

    st.download_button(
        label="📥 ดาวน์โหลดสต๊อก (CSV)",
        data=csv_data,
        file_name="stock_data.csv",
        mime="text/csv"
    )

    st.subheader("สต๊อกสินค้า")

    if df_stock_display.empty:
        st.info("ไม่พบข้อมูลสินค้าในเงื่อนไขที่เลือก")
    else:
        st.dataframe(
            df_stock_display[display_cols].style.apply(highlight_low_stock, axis=1),
            use_container_width=True,
            hide_index=True
        )
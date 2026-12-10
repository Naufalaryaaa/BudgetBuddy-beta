from datetime import date, datetime
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import database as db
from ui_theme import (
    AUTO_BUDGET_CARDS,
    esc,
    format_rp,
    get_custom_css,
    normalize_expense_bucket,
    render_category_card_html,
    render_tx_row_html,
    svg_icon,
)

st.set_page_config(
    page_title="BudgetBuddy",
    page_icon="💳",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(get_custom_css(), unsafe_allow_html=True)

EXPENSE_CATEGORIES = [c["key"] for c in AUTO_BUDGET_CARDS]
INCOME_CATEGORIES = ["Gaji & Utama", "Pemasukan Lainnya"]
BILL_CATEGORIES = ["Tagihan & Utilitas", "Pendidikan", "Hiburan", "Lainnya"]

MONTH_NAMES_ID = {
    "01": "Januari",
    "02": "Februari",
    "03": "Maret",
    "04": "April",
    "05": "Mei",
    "06": "Juni",
    "07": "Juli",
    "08": "Agustus",
    "09": "September",
    "10": "Oktober",
    "11": "November",
    "12": "Desember",
}


def format_month_label(ym: str) -> str:
    if ym == "Semua":
        return "Semua Bulan"
    try:
        y, m = ym.split("-")
        return f"{MONTH_NAMES_ID.get(m, m)} {y}"
    except ValueError:
        return ym


def parse_date_safe(date_str: str) -> date:
    try:
        return datetime.strptime(str(date_str)[:10], "%Y-%m-%d").date()
    except Exception:
        return date.today()


def init_session():
    for k, v in {
        "user_id": None,
        "username": None,
        "hide_balance": False,
        "nav_view": "Ringkasan",
    }.items():
        if k not in st.session_state:
            st.session_state[k] = v


def render_auth_screen():
    _, mid, _ = st.columns([1, 1.3, 1])
    with mid:
        st.markdown(
            f"""
            <div style="text-align:center;margin:1rem 0 1.5rem 0;">
                <div style="width:44px;height:44px;border-radius:14px;background:#2563EB;color:#FFFFFF;display:inline-flex;align-items:center;justify-content:center;">
                    {svg_icon('wallet', 20, '#FFFFFF', 2.0)}
                </div>
                <h1 style="margin:0.75rem 0 0.25rem 0;font-size:1.55rem;font-weight:700;letter-spacing:-0.025em;color:#111114;">BudgetBuddy</h1>
                <p style="margin:0;font-size:0.9rem;color:#5C5C66;">Catat pemasukan, pengeluaran, dan tagihan harian.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        tab_login, tab_reg = st.tabs(["Masuk", "Buat Akun"])
        with tab_login:
            with st.form("login_form"):
                username = st.text_input("Username", placeholder="Masukkan username")
                password = st.text_input("Password", type="password", placeholder="Masukkan password")
                if st.form_submit_button("Masuk", use_container_width=True):
                    user = db.get_user(username, password)
                    if user:
                        st.session_state["user_id"] = user[0]
                        st.session_state["username"] = user[1]
                        st.session_state["nav_view"] = "Ringkasan"
                        st.rerun()
                    else:
                        st.error("Username atau password salah.")

            if st.button("Coba Akun Demo", use_container_width=True):
                uid, uname = db.get_or_create_demo_user()
                st.session_state["user_id"] = uid
                st.session_state["username"] = uname
                st.session_state["nav_view"] = "Ringkasan"
                st.rerun()

        with tab_reg:
            with st.form("reg_form"):
                new_u = st.text_input("Username Baru", placeholder="Pilih username")
                new_p = st.text_input("Password", type="password", placeholder="Minimal 4 karakter")
                if st.form_submit_button("Buat Akun", use_container_width=True):
                    if not new_u.strip() or len(new_p) < 4:
                        st.error("Isi username dan password minimal 4 karakter.")
                    else:
                        try:
                            uid = db.create_user(new_u, new_p)
                            st.session_state["user_id"] = uid
                            st.session_state["username"] = new_u.strip()
                            st.session_state["nav_view"] = "Ringkasan"
                            st.rerun()
                        except Exception:
                            st.error("Username sudah digunakan.")


def render_sidebar(username: str):
    with st.sidebar:
        st.markdown(
            f"""
            <div style="display:flex;align-items:center;gap:10px;padding:0.2rem 0 1.2rem 0;border-bottom:1px solid #E6E6EA;margin-bottom:1rem;">
                <div style="width:36px;height:36px;border-radius:10px;background:#2563EB;color:#FFFFFF;display:flex;align-items:center;justify-content:center;">
                    {svg_icon('wallet', 18, '#FFFFFF', 2.0)}
                </div>
                <span style="font-size:1.05rem;font-weight:700;letter-spacing:-0.02em;color:#111114;">BudgetBuddy</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        for label in ["Ringkasan", "Transaksi", "Tagihan"]:
            active = st.session_state["nav_view"] == label
            prefix = "—  " if active else ""
            if st.button(f"{prefix}{label}", key=f"nav_{label}", use_container_width=True):
                st.session_state["nav_view"] = label
                st.rerun()

        st.markdown("<div style='height:2rem;'></div>", unsafe_allow_html=True)
        initials = (username[:2] or "BB").upper()
        st.markdown(
            f"""
            <div style="display:flex;align-items:center;gap:10px;padding:0.65rem;border-radius:12px;background:#F6F6F7;border:1px solid #E6E6EA;margin-bottom:0.75rem;">
                <div style="width:32px;height:32px;border-radius:8px;background:#111114;color:#FFFFFF;display:flex;align-items:center;justify-content:center;font-weight:600;font-size:0.78rem;">
                    {esc(initials)}
                </div>
                <div style="min-width:0;">
                    <div style="font-size:0.86rem;font-weight:600;color:#111114;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{esc(username)}</div>
                    <div style="font-size:0.74rem;color:#8C8C96;">Akun aktif</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Keluar", key="logout_btn", use_container_width=True):
            st.session_state["user_id"] = None
            st.session_state["username"] = None
            st.rerun()


def render_donut_chart(total_income: float, total_expense: float):
    if total_income <= 0 and total_expense <= 0:
        st.markdown('<div class="bb-empty">Belum ada data grafik.</div>', unsafe_allow_html=True)
        return

    inc_pct = (total_income / (total_income + total_expense) * 100.0) if (total_income + total_expense) > 0 else 0.0
    fig = go.Figure(
        data=[
            go.Pie(
                labels=["Pendapatan", "Pengeluaran"],
                values=[total_income, total_expense],
                hole=0.64,
                marker=dict(colors=["#2563EB", "#FF6B4A"], line=dict(color="#FFFFFF", width=3)),
                textinfo="percent",
                textfont=dict(family="Plus Jakarta Sans", size=12),
                hovertemplate="<b>%{label}</b><br>Rp %{value:,.0f} (%{percent})<extra></extra>",
            )
        ]
    )
    fig.update_layout(
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        margin=dict(t=8, b=8, l=8, r=8),
        height=215,
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.16,
            xanchor="center",
            x=0.5,
            font=dict(family="DM Sans", size=12, color="#5C5C66"),
        ),
        annotations=[
            dict(
                text=f"<b>{inc_pct:.0f}%</b><br><span style='font-size:11px;color:#8C8C96;'>Pendapatan</span>",
                x=0.5,
                y=0.5,
                showarrow=False,
                font=dict(family="DM Sans", size=16, color="#111114"),
            )
        ],
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


def render_quick_entry_card(user_id: int):
    st.markdown(
        '<div class="bb-sec-head"><h2 class="bb-sec-title">Catat Cepat</h2><span class="bb-sec-meta">Tambah transaksi atau tagihan</span></div>',
        unsafe_allow_html=True,
    )
    mode = st.radio(
        "Mode Catat",
        ["Pengeluaran", "Pendapatan", "Tagihan"],
        horizontal=True,
        label_visibility="collapsed",
        key="catat_mode",
    )

    with st.form("catat_cepat_form", clear_on_submit=True):
        if mode == "Tagihan":
            c1, c2, c3, c4 = st.columns(4)
            with c1:
                bill_amt = st.number_input("Nominal (Rp)", min_value=0.0, step=10000.0, format="%.0f")
            with c2:
                bill_cat = st.selectbox("Kategori", BILL_CATEGORIES)
            with c3:
                bill_desc = st.text_input("Nama Tagihan", placeholder="Contoh: Internet Fiber")
            with c4:
                bill_due = st.date_input("Jatuh Tempo", value=date.today())

            if st.form_submit_button("Simpan Tagihan", use_container_width=True):
                if bill_amt <= 0 or not bill_desc.strip():
                    st.error("Isi nama tagihan dan nominal lebih dari Rp 0.")
                else:
                    db.add_bill(user_id, bill_due.strftime("%Y-%m-%d"), bill_cat, bill_desc, bill_amt)
                    st.success("Tagihan disimpan.")
                    st.rerun()
        else:
            c1, c2, c3, c4 = st.columns(4)
            with c1:
                tx_amt = st.number_input("Nominal (Rp)", min_value=0.0, step=10000.0, format="%.0f")
            with c2:
                cat_pool = EXPENSE_CATEGORIES if mode == "Pengeluaran" else INCOME_CATEGORIES
                tx_cat = st.selectbox("Kategori", cat_pool)
            with c3:
                tx_desc = st.text_input("Catatan", placeholder="Contoh: Makan Siang" if mode == "Pengeluaran" else "Contoh: Gaji Bulanan")
            with c4:
                tx_date = st.date_input("Tanggal", value=date.today())

            if st.form_submit_button("Simpan Transaksi", use_container_width=True):
                if tx_amt <= 0 or not tx_desc.strip():
                    st.error("Isi catatan dan nominal lebih dari Rp 0.")
                else:
                    db.add_transaction(user_id, tx_date.strftime("%Y-%m-%d"), mode, tx_desc, tx_amt, subcategory=tx_cat)
                    st.success("Transaksi disimpan.")
                    st.rerun()


def render_bills_list(user_id: int, bills: list, limit: int = 5):
    if not bills:
        st.markdown('<div class="bb-empty">Belum ada tagihan.</div>', unsafe_allow_html=True)
        return

    today = date.today()
    for bill in bills[:limit]:
        is_paid = bill["status"] == "Lunas"
        diff = (parse_date_safe(bill["due_date"]) - today).days
        if is_paid:
            b_cls, b_txt = "done", "Lunas"
        elif diff < 0:
            b_cls, b_txt = "warn", f"Telat {abs(diff)} hr"
        elif diff <= 5:
            b_cls, b_txt = "warn", f"H-{diff}" if diff > 0 else "Hari ini"
        else:
            b_cls, b_txt = "accent", f"{diff} hari lagi"

        cat_l = (bill["category"] or "").lower()
        ic = "wifi" if "util" in cat_l else ("book" if "pend" in cat_l else "droplet")

        bc1, bc2 = st.columns([3.0, 1.0])
        with bc1:
            st.markdown(
                f"""
                <div class="bb-tx-row" style="padding:0.65rem 0;border-bottom:1px solid #F0F0F3;">
                    <div class="bb-tx-left">
                        <div class="bb-ic-box">{svg_icon(ic, size=16, color='#111114')}</div>
                        <div style="min-width:0;">
                            <p class="bb-tx-title">{esc(bill['description'])}</p>
                            <div class="bb-tx-sub bb-tabular">{format_rp(bill['amount'])} &bull; <span class="bb-badge {b_cls}">{b_txt}</span></div>
                        </div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with bc2:
            st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
            if not is_paid:
                if st.button("Lunas", key=f"pay_{bill['id']}", use_container_width=True):
                    db.toggle_bill_status(bill["id"], user_id, "Lunas")
                    db.add_transaction(
                        user_id,
                        date.today().strftime("%Y-%m-%d"),
                        "Pengeluaran",
                        f"Tagihan: {bill['description']}",
                        bill["amount"],
                        subcategory="Tagihan & Utilitas",
                    )
                    st.rerun()
            else:
                if st.button("Hapus", key=f"delb_{bill['id']}", use_container_width=True):
                    db.delete_bill(bill["id"], user_id)
                    st.rerun()


def render_dashboard_app():
    user_id = st.session_state["user_id"]
    username = st.session_state["username"]
    render_sidebar(username)

    transactions = db.get_transactions(user_id)
    bills = db.get_bills(user_id)

    current_ym = date.today().strftime("%Y-%m")
    months = sorted({str(t["date"])[:7] for t in transactions if t.get("date")}, reverse=True)
    if current_ym not in months:
        months = [current_ym] + months
    month_options = ["Semua"] + months

    h1, h2, h3 = st.columns([2.8, 1.15, 0.85])
    with h1:
        st.markdown(
            f"""
            <div>
                <h1 class="bb-hello">Halo, {esc(username)}</h1>
                <p class="bb-hello-sub">Ringkasan arus kas dan pengeluaranmu.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with h2:
        selected_month = st.selectbox(
            "Periode",
            month_options,
            index=0,
            format_func=format_month_label,
            label_visibility="collapsed",
        )
    with h3:
        eye_lbl = "Tampilkan" if st.session_state["hide_balance"] else "Sembunyikan"
        if st.button(eye_lbl, use_container_width=True):
            st.session_state["hide_balance"] = not st.session_state["hide_balance"]
            st.rerun()

    period_tx = (
        transactions
        if selected_month == "Semua"
        else [t for t in transactions if str(t["date"]).startswith(selected_month)]
    )
    total_income = sum(float(t["amount"] or 0) for t in period_tx if t["category"] == "Pendapatan")
    total_expense = sum(float(t["amount"] or 0) for t in period_tx if t["category"] == "Pengeluaran")
    balance = total_income - total_expense

    hide = st.session_state["hide_balance"]
    bal_txt = "Rp ••••••••" if hide else format_rp(balance)
    inc_txt = "Rp ••••••" if hide else format_rp(total_income, show_sign=True)
    exp_txt = "Rp ••••••" if hide else format_rp(-total_expense if total_expense > 0 else 0, show_sign=True)

    view = st.session_state["nav_view"]

    if view == "Ringkasan":
        # TOP ROW: Sculpted Cobalt-Indigo Balance Card + Cobalt-Coral Donut Chart
        top_l, top_r = st.columns([1.45, 1.0], gap="large")
        with top_l:
            st.markdown(
                f"""
                <div class="bb-cobalt-hero">
                    <div>
                        <div class="bb-hero-label">Saldo Saat Ini &bull; {esc(format_month_label(selected_month))}</div>
                        <div class="bb-hero-bal bb-tabular">{bal_txt}</div>
                    </div>
                    <div class="bb-hero-pills">
                        <span class="bb-pill-inc bb-tabular">Pendapatan {inc_txt}</span>
                        <span class="bb-pill-exp bb-tabular">Pengeluaran {exp_txt}</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with top_r:
            st.markdown(
                '<div style="font-size:0.9rem;font-weight:600;color:#5C5C66;margin-bottom:0.2rem;">Pendapatan vs Pengeluaran</div>',
                unsafe_allow_html=True,
            )
            render_donut_chart(total_income, total_expense)

        # ROW 2: 4 Clean Neutral Budget Cards
        bucket_totals = {c["key"]: 0.0 for c in AUTO_BUDGET_CARDS}
        for tx in period_tx:
            if tx["category"] == "Pengeluaran":
                bucket_totals[normalize_expense_bucket(tx.get("subcategory", ""))] += float(tx["amount"] or 0)

        st.markdown(
            """
            <div class="bb-sec-head">
                <h2 class="bb-sec-title">Pengeluaran per Kategori</h2>
                <span class="bb-sec-meta">Otomatis dari riwayat</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
        c1, c2, c3, c4 = st.columns(4)
        for col, card in zip([c1, c2, c3, c4], AUTO_BUDGET_CARDS):
            with col:
                st.markdown(render_category_card_html(card, bucket_totals[card["key"]], total_expense), unsafe_allow_html=True)

        # ROW 3: Catat Cepat
        render_quick_entry_card(user_id)

        # ROW 4: Riwayat Transaksi + Catatan Tagihan
        st.markdown("<div style='height:6px;'></div>", unsafe_allow_html=True)
        b1, b2 = st.columns([1.3, 1.0], gap="large")
        with b1:
            t_l, t_r = st.columns([1.8, 0.9])
            with t_l:
                st.markdown('<h3 class="bb-sec-title" style="margin:0.3rem 0 0.7rem 0;">Riwayat Transaksi</h3>', unsafe_allow_html=True)
            with t_r:
                if period_tx:
                    exp_df = pd.DataFrame(
                        [
                            {
                                "Tanggal": t["date"],
                                "Tipe": t["category"],
                                "Kategori": t["subcategory"],
                                "Deskripsi": t["description"],
                                "Jumlah": t["amount"],
                            }
                            for t in period_tx
                        ]
                    )
                    st.download_button(
                        "Unduh CSV",
                        data=exp_df.to_csv(index=False).encode("utf-8-sig"),
                        file_name=f"budgetbuddy_{selected_month}.csv",
                        mime="text/csv",
                        use_container_width=True,
                    )
            if period_tx:
                st.markdown(f'<div class="bb-card">{"".join(render_tx_row_html(t) for t in period_tx[:6])}</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="bb-empty">Belum ada transaksi.</div>', unsafe_allow_html=True)

        with b2:
            st.markdown('<h3 class="bb-sec-title" style="margin:0.3rem 0 0.7rem 0;">Catatan Tagihan</h3>', unsafe_allow_html=True)
            render_bills_list(user_id, bills, limit=5)

    elif view == "Transaksi":
        st.markdown('<div class="bb-sec-head"><h2 class="bb-sec-title">Semua Transaksi</h2></div>', unsafe_allow_html=True)
        f1, f2, f3 = st.columns([1.1, 1.8, 1.0])
        with f1:
            ftype = st.selectbox("Tipe", ["Semua", "Pendapatan", "Pengeluaran"])
        with f2:
            fq = st.text_input("Cari", placeholder="Ketik deskripsi atau kategori...")
        filtered = [
            t
            for t in period_tx
            if (ftype == "Semua" or t["category"] == ftype)
            and (not fq.strip() or fq.strip().lower() in f"{t['description']} {t['subcategory']}".lower())
        ]
        with f3:
            st.markdown("<div style='height:28px;'></div>", unsafe_allow_html=True)
            if filtered:
                exp_df = pd.DataFrame(filtered)[["date", "category", "subcategory", "description", "amount"]]
                st.download_button("Unduh CSV", exp_df.to_csv(index=False).encode("utf-8-sig"), "budgetbuddy_transaksi.csv", "text/csv", use_container_width=True)

        if filtered:
            st.markdown(f'<div class="bb-card">{"".join(render_tx_row_html(t) for t in filtered)}</div>', unsafe_allow_html=True)
            with st.expander("Hapus Transaksi"):
                dmap = {f"{t['date']} — {t['description']} ({format_rp(t['amount'])})": t["id"] for t in filtered}
                pick = st.selectbox("Pilih transaksi", list(dmap.keys()))
                if st.button("Hapus Terpilih"):
                    db.delete_transaction(dmap[pick], user_id)
                    st.rerun()
        else:
            st.markdown('<div class="bb-empty">Tidak ada transaksi yang cocok.</div>', unsafe_allow_html=True)

    elif view == "Tagihan":
        c_left, c_right = st.columns([1.0, 1.35], gap="large")
        with c_left:
            with st.form("bills_page_add", clear_on_submit=True):
                st.markdown("**Tambah Tagihan**")
                b_desc = st.text_input("Nama Tagihan", placeholder="Contoh: Internet Fiber")
                b_cat = st.selectbox("Kategori", BILL_CATEGORIES)
                b_amt = st.number_input("Nominal (Rp)", min_value=0.0, step=10000.0, format="%.0f")
                b_due = st.date_input("Jatuh Tempo", value=date.today())
                if st.form_submit_button("Simpan Tagihan", use_container_width=True):
                    if b_amt <= 0 or not b_desc.strip():
                        st.error("Isi nama tagihan dan nominal valid.")
                    else:
                        db.add_bill(user_id, b_due.strftime("%Y-%m-%d"), b_cat, b_desc, b_amt)
                        st.success("Tagihan disimpan.")
                        st.rerun()
        with c_right:
            st.markdown('<div class="bb-sec-head" style="margin-top:0;"><h2 class="bb-sec-title">Semua Tagihan</h2></div>', unsafe_allow_html=True)
            render_bills_list(user_id, bills, limit=50)


def main():
    init_session()
    if st.session_state["user_id"] is None:
        render_auth_screen()
    else:
        render_dashboard_app()


if __name__ == "__main__":
    main()

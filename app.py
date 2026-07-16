import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date
import io

# Import local components
import database as db
import styles as st_styles

# Initialize Page Settings
st.set_page_config(
    page_title="WealthFlow | Multi-Color Expense Tracker",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize Database
db.init_db()

# Apply Premium CSS Styles
st_styles.apply_styles()

# Define Color Palette for Charts (Vibrant Multi-Color scheme)
COLOR_PALETTE = ['#8A2BE2', '#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#ec4899', '#14b8a6', '#06b6d4', '#f43f5e', '#f97316']
INCOME_COLOR = '#10b981' # Emerald Green
EXPENSE_COLOR = '#ef4444' # Crimson Red

# Sidebar Header
st.sidebar.markdown("""
    <div class="sidebar-header">
        <div class="sidebar-logo">💰</div>
        <h2 style='margin:0; font-weight:700; background: linear-gradient(135deg, #a855f7, #3b82f6); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>WealthFlow</h2>
        <p style='margin:0; color:#9CA3AF; font-size:0.85rem;'>Smart Financial Assistant</p>
    </div>
""", unsafe_allow_html=True)

# Navigation Menu
menu_options = {
    "📊 Dashboard": "dashboard",
    "💸 Transactions Logger": "transactions",
    "🎯 Budgets & Goals": "budgets",
    "⚙️ Settings & Backup": "settings"
}
selected_page_icon = st.sidebar.radio("Navigate", list(menu_options.keys()))
current_page = menu_options[selected_page_icon]

# Sidebar Quick Metrics Info
st.sidebar.markdown("<br><hr style='border-color: rgba(255,255,255,0.08);'><br>", unsafe_allow_html=True)
kpis = db.get_kpis()
net_balance = kpis["net_balance"]
balance_color = "trend-up" if net_balance >= 0 else "trend-down"
balance_sign = "+" if net_balance >= 0 else ""

st.sidebar.markdown(f"""
    <div style="background: rgba(30, 34, 43, 0.4); border: 1px solid rgba(255,255,255,0.05); padding: 1.2rem; border-radius: 12px; text-align: center;">
        <div style="font-size: 0.8rem; text-transform: uppercase; color: #9CA3AF; letter-spacing: 0.05em; font-weight: 500;">Net Balance</div>
        <div style="font-size: 1.6rem; font-weight: 700; color: #FAFAFA; margin: 0.3rem 0;">${net_balance:,.2f}</div>
        <span class="{balance_color}" style="font-size: 0.85rem; font-weight: 600;">{balance_sign}${net_balance:,.2f} Net</span>
    </div>
""", unsafe_allow_html=True)

# Main Title Headers
st.markdown("<h1 class='main-title'>WealthFlow Expense Tracker</h1>", unsafe_allow_html=True)
st.markdown("<p class='sub-title'>Log transactions, construct budgets, set savings goals, and visualize cash flow dynamics.</p>", unsafe_allow_html=True)

# ==========================================
# PAGE: DASHBOARD
# ==========================================
if current_page == "dashboard":
    # 1. Metric Cards Row
    savings_rate = kpis["savings_rate"]
    savings_rate_text = f"Rate: {savings_rate:.1f}%"
    savings_rate_class = "trend-up" if savings_rate >= 20 else ("trend-neutral" if savings_rate >= 0 else "trend-down")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(st_styles.render_metric_card(
            label="Total Income", 
            value=f"${kpis['total_income']:,.2f}", 
            trend_text="Cash Inflow", 
            trend_class="trend-up", 
            card_class="card-income"
        ), unsafe_allow_html=True)
    with col2:
        st.markdown(st_styles.render_metric_card(
            label="Total Expenses", 
            value=f"${kpis['total_expense']:,.2f}", 
            trend_text="Cash Outflow", 
            trend_class="trend-down", 
            card_class="card-expense"
        ), unsafe_allow_html=True)
    with col3:
        st.markdown(st_styles.render_metric_card(
            label="Net Balance", 
            value=f"${kpis['net_balance']:,.2f}", 
            trend_text="Available Funds", 
            trend_class=balance_color, 
            card_class="card-balance"
        ), unsafe_allow_html=True)
    with col4:
        st.markdown(st_styles.render_metric_card(
            label="Savings Rate", 
            value=f"{savings_rate:.1f}%", 
            trend_text="Target: 20.0%", 
            trend_class=savings_rate_class, 
            card_class="card-savings"
        ), unsafe_allow_html=True)

    # 2. Charts Section
    st.markdown("<div class='section-header'>📊 Financial Visualizations</div>", unsafe_allow_html=True)
    
    df_transactions = db.get_all_transactions()
    
    if df_transactions.empty:
        st.warning("⚠️ No financial transactions recorded yet. Go to 'Transactions Logger' to input your first cash flow item!")
    else:
        chart_col1, chart_col2 = st.columns(2)
        
        # Donut Chart for Expense Categories
        with chart_col1:
            df_cat = db.get_category_spending()
            if df_cat.empty:
                st.info("💡 No expenses recorded yet. Make some expense transactions to see the category breakdown.")
            else:
                st.markdown("<h4 style='text-align: center; margin-bottom: 0.5rem;'>Expense Distribution by Category</h4>", unsafe_allow_html=True)
                fig_pie = px.pie(
                    df_cat, 
                    values='amount', 
                    names='category', 
                    hole=0.45,
                    color_discrete_sequence=COLOR_PALETTE
                )
                fig_pie.update_traces(
                    textposition='inside', 
                    textinfo='percent+label',
                    marker=dict(line=dict(color='#0E1117', width=2))
                )
                fig_pie.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font_color='#FAFAFA',
                    showlegend=False,
                    height=320,
                    margin=dict(t=10, b=10, l=10, r=10)
                )
                st.plotly_chart(fig_pie, use_container_width=True)
                
        # Income vs Expense Trend Bar Chart
        with chart_col2:
            st.markdown("<h4 style='text-align: center; margin-bottom: 0.5rem;'>Income vs. Expense Trend</h4>", unsafe_allow_html=True)
            df_trend = db.get_monthly_trend()
            if len(df_trend) == 0:
                st.info("💡 Input transactions spanning over dates to view monthly comparative trends.")
            else:
                fig_trend = go.Figure()
                fig_trend.add_trace(go.Bar(
                    x=df_trend['month'], 
                    y=df_trend['Income'], 
                    name='Income', 
                    marker_color=INCOME_COLOR,
                    round=True
                ))
                fig_trend.add_trace(go.Bar(
                    x=df_trend['month'], 
                    y=df_trend['Expense'], 
                    name='Expense', 
                    marker_color=EXPENSE_COLOR,
                    round=True
                ))
                fig_trend.update_layout(
                    barmode='group',
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font_color='#FAFAFA',
                    height=320,
                    margin=dict(t=10, b=10, l=10, r=10),
                    xaxis=dict(showgrid=False, color='#9CA3AF'),
                    yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.05)', color='#9CA3AF'),
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
                )
                st.plotly_chart(fig_trend, use_container_width=True)

        chart_col3, chart_col4 = st.columns(2)
        
        # Payment Method distribution
        with chart_col3:
            st.markdown("<h4 style='text-align: center; margin-bottom: 0.5rem;'>Payment Method Breakdown</h4>", unsafe_allow_html=True)
            df_pm = db.get_payment_method_distribution()
            if df_pm.empty:
                st.info("💡 No transaction methods available to graph.")
            else:
                fig_pm = px.bar(
                    df_pm,
                    x='payment_method',
                    y='amount',
                    color='type',
                    barmode='group',
                    color_discrete_map={'Income': INCOME_COLOR, 'Expense': EXPENSE_COLOR},
                    labels={'amount': 'Total Amount ($)', 'payment_method': 'Method', 'type': 'Type'}
                )
                fig_pm.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font_color='#FAFAFA',
                    height=300,
                    margin=dict(t=10, b=10, l=10, r=10),
                    xaxis=dict(showgrid=False, color='#9CA3AF'),
                    yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.05)', color='#9CA3AF'),
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
                )
                st.plotly_chart(fig_pm, use_container_width=True)
                
        # Recent transactions view
        with chart_col4:
            st.markdown("<h4 style='text-align: center; margin-bottom: 0.5rem;'>Recent Cash Flows</h4>", unsafe_allow_html=True)
            recent_tx = df_transactions.head(5).copy()
            
            # Format and present clean recent logs
            if not recent_tx.empty:
                # Add indicator styling for readable categories
                def format_row(row):
                    color = "color:#10b981;" if row['type'] == 'Income' else "color:#ef4444;"
                    sign = "+" if row['type'] == 'Income' else "-"
                    return f"<span style='{color} font-weight:600;'>{sign}${row['amount']:,.2f}</span>"
                
                recent_tx['DisplayAmount'] = recent_tx.apply(format_row, axis=1)
                
                html_table = """
                <table style='width:100%; border-collapse: collapse; text-align: left; font-size: 0.95rem; color:#FAFAFA;'>
                    <thead>
                        <tr style='border-bottom: 1.px solid rgba(255,255,255,0.1); color:#9CA3AF;'>
                            <th style='padding: 8px;'>Date</th>
                            <th style='padding: 8px;'>Category</th>
                            <th style='padding: 8px;'>Method</th>
                            <th style='padding: 8px; text-align:right;'>Amount</th>
                        </tr>
                    </thead>
                    <tbody>
                """
                for idx, row in recent_tx.iterrows():
                    html_table += f"""
                        <tr style='border-bottom: 1px solid rgba(255,255,255,0.04);'>
                            <td style='padding: 10px 8px;'>{row['date']}</td>
                            <td style='padding: 10px 8px;'>{row['category']}</td>
                            <td style='padding: 10px 8px;'>{row['payment_method']}</td>
                            <td style='padding: 10px 8px; text-align:right;'>{row['DisplayAmount']}</td>
                        </tr>
                    """
                html_table += "</tbody></table>"
                st.markdown(html_table, unsafe_allow_html=True)
            else:
                st.write("No logs recorded.")

# ==========================================
# PAGE: TRANSACTIONS LOGGER
# ==========================================
elif current_page == "transactions":
    st.markdown("<div class='section-header'>💸 Log & Manage Transactions</div>", unsafe_allow_html=True)
    
    tab_add, tab_manage = st.tabs(["➕ Add New Transaction", "✏️ Edit & Delete Transactions"])
    
    # --- Form to Add ---
    with tab_add:
        col_type, col_amt, col_cat = st.columns(3)
        with col_type:
            t_type = st.selectbox("Transaction Type", ["Expense", "Income"])
            
        # Category options depend on Income or Expense
        expense_cats = ["🍔 Food & Dining", "Rent & Housing", "🚗 Transport & Travel", "💡 Utilities & Bills", "🎬 Entertainment", "🛒 Shopping", "🏥 Health & Medical", "🎓 Education", "🧩 Miscellaneous"]
        income_cats = ["💼 Salary & Bonus", "💸 Freelance / Side Job", "📈 Investments", "🎁 Gifts", "🧩 Other Income"]
        
        with col_cat:
            categories_list = expense_cats if t_type == "Expense" else income_cats
            category = st.selectbox("Category", categories_list)
            
        with col_amt:
            amount = st.number_input("Amount ($)", min_value=0.0, step=10.0, format="%.2f")
            
        col_date, col_pm, col_desc = st.columns(3)
        with col_date:
            t_date = st.date_input("Transaction Date", date.today())
            
        with col_pm:
            payment_method = st.selectbox("Payment Method", ["Cash", "Credit Card", "Debit Card", "UPI / Digital Wallet", "Bank Transfer"])
            
        with col_desc:
            description = st.text_input("Short Description / Notes", max_chars=120)
            
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("Submit Transaction", use_container_width=True):
            if amount <= 0:
                st.error("❌ Transaction amount must be greater than zero.")
            else:
                db.add_transaction(
                    t_type=t_type,
                    amount=amount,
                    category=category,
                    date=t_date.strftime("%Y-%m-%d"),
                    payment_method=payment_method,
                    description=description
                )
                st.success("✅ Transaction successfully logged!")
                st.balloons()
                st.rerun()

    # --- Manage existing records ---
    with tab_manage:
        df_all = db.get_all_transactions()
        if df_all.empty:
            st.info("No transactions logged yet.")
        else:
            st.markdown("##### Full Transaction Log")
            st.dataframe(df_all, use_container_width=True, hide_index=True)
            
            st.markdown("<hr style='border-color: rgba(255,255,255,0.05);'>", unsafe_allow_html=True)
            st.markdown("##### Remove or Edit a Transaction")
            
            # Select by matching list ID
            df_all['display_label'] = df_all.apply(lambda r: f"ID: {r['id']} | {r['date']} | {r['type']} - {r['category']} (${r['amount']})", axis=1)
            selected_tx_label = st.selectbox("Select Transaction to Modify", df_all['display_label'].tolist())
            
            selected_id = int(selected_tx_label.split(" | ")[0].split(": ")[1])
            selected_row = df_all[df_all['id'] == selected_id].iloc[0]
            
            edit_col1, edit_col2 = st.columns(2)
            
            with edit_col1:
                if st.button("🚨 Delete Selected Transaction", use_container_width=True):
                    db.delete_transaction(selected_id)
                    st.success(f"Transaction ID {selected_id} deleted successfully.")
                    st.rerun()
                    
            with edit_col2:
                show_edit = st.checkbox("⚙️ Edit Selected Transaction Details")
                
            if show_edit:
                st.markdown("---")
                st.markdown("Update details for transaction ID: **" + str(selected_id) + "**")
                
                col_type_e, col_amt_e, col_cat_e = st.columns(3)
                with col_type_e:
                    type_e = st.selectbox("Type", ["Expense", "Income"], index=0 if selected_row['type'] == "Expense" else 1)
                with col_amt_e:
                    amt_e = st.number_input("Amount ($)", value=float(selected_row['amount']), min_value=0.0, step=5.0, format="%.2f", key="edit_amt")
                with col_cat_e:
                    cats_e_list = expense_cats if type_e == "Expense" else income_cats
                    default_idx = 0
                    if selected_row['category'] in cats_e_list:
                        default_idx = cats_e_list.index(selected_row['category'])
                    cat_e = st.selectbox("Category", cats_e_list, index=default_idx, key="edit_cat")
                    
                col_date_e, col_pm_e, col_desc_e = st.columns(3)
                with col_date_e:
                    parsed_date = datetime.strptime(selected_row['date'], "%Y-%m-%d").date()
                    date_e = st.date_input("Date", parsed_date, key="edit_date")
                with col_pm_e:
                    pm_options = ["Cash", "Credit Card", "Debit Card", "UPI / Digital Wallet", "Bank Transfer"]
                    default_pm_idx = 0
                    if selected_row['payment_method'] in pm_options:
                        default_pm_idx = pm_options.index(selected_row['payment_method'])
                    pm_e = st.selectbox("Payment Method", pm_options, index=default_pm_idx, key="edit_pm")
                with col_desc_e:
                    desc_e = st.text_input("Description", value=selected_row['description'], key="edit_desc")
                
                if st.button("Save Updates", use_container_width=True):
                    db.update_transaction(
                        t_id=selected_id,
                        t_type=type_e,
                        amount=amt_e,
                        category=cat_e,
                        date=date_e.strftime("%Y-%m-%d"),
                        payment_method=pm_e,
                        description=desc_e
                    )
                    st.success("✅ Transaction updated successfully!")
                    st.rerun()

# ==========================================
# PAGE: BUDGETS & GOALS
# ==========================================
elif current_page == "budgets":
    st.markdown("<div class='section-header'>🎯 Budgets & Savings Goals</div>", unsafe_allow_html=True)
    
    tab_budgets, tab_goals = st.tabs(["💰 Category Budgets", "🏆 Savings Goals"])
    
    # --- Budgets Tab ---
    with tab_budgets:
        col_b1, col_b2 = st.columns([1, 2])
        
        with col_b1:
            st.markdown("##### Set Monthly Budget")
            expense_cats_only = ["🍔 Food & Dining", "Rent & Housing", "🚗 Transport & Travel", "💡 Utilities & Bills", "🎬 Entertainment", "🛒 Shopping", "🏥 Health & Medical", "🎓 Education", "🧩 Miscellaneous"]
            b_cat = st.selectbox("Expense Category", expense_cats_only)
            b_limit = st.number_input("Monthly Limit ($)", min_value=0.0, step=50.0, format="%.2f")
            
            if st.button("Set / Update Budget", use_container_width=True):
                if b_limit <= 0:
                    st.error("❌ Budget limit must be positive.")
                else:
                    db.set_budget(b_cat, b_limit)
                    st.success(f"Budget for {b_cat} configured to ${b_limit:,.2f}")
                    st.rerun()
                    
            st.markdown("<br>", unsafe_allow_html=True)
            # Delete Budget subform
            existing_budgets_list = db.get_all_budgets()
            if not existing_budgets_list.empty:
                st.markdown("##### Remove Budget")
                b_del_cat = st.selectbox("Select Budget to Remove", existing_budgets_list['category'].tolist())
                if st.button("Delete Budget Limit", use_container_width=True):
                    db.delete_budget(b_del_cat)
                    st.success(f"Budget for {b_del_cat} deleted.")
                    st.rerun()
                    
        with col_b2:
            st.markdown("##### Budget Utilization (Current Month)")
            df_bvs = db.get_budget_vs_spending()
            
            if df_bvs.empty:
                st.info("💡 Set monthly category limits on the left to track budgets and check over-spending warnings.")
            else:
                for idx, row in df_bvs.iterrows():
                    # Custom progress bars with color thresholds
                    pct = (row['actual_spent'] / row['budget_limit'] * 100) if row['budget_limit'] > 0 else 0
                    pct = min(pct, 100.0) # Cap display at 100%
                    
                    if pct >= 100:
                        bar_color = "#ef4444" # red
                        bg_class = "budget-alert"
                        status_text = "🚨 Over Budget!"
                    elif pct >= 80:
                        bar_color = "#eab308" # amber/yellow
                        bg_class = "budget-warning"
                        status_text = "⚠️ Warning (80%+)"
                    else:
                        bar_color = "#10b981" # green
                        bg_class = "budget-safe"
                        status_text = "✅ Safe"
                        
                    remaining = row['budget_limit'] - row['actual_spent']
                    remaining_text = f"Remaining: ${remaining:,.2f}" if remaining >= 0 else f"Exceeded by: ${abs(remaining):,.2f}"
                    
                    html_bar = f"""
                    <div class="{bg_class}">
                        <div class="progress-label-container">
                            <span class="label-highlight">{row['category']}</span>
                            <span class="value-highlight">${row['actual_spent']:,.2f} / ${row['budget_limit']:,.2f} ({row['pct_used']}%)</span>
                        </div>
                        <div style="background-color: rgba(255, 255, 255, 0.1); border-radius: 8px; height: 10px; width: 100%; overflow: hidden; margin: 0.5rem 0;">
                            <div style="background-color: {bar_color}; width: {pct}%; height: 100%; border-radius: 8px; transition: width 0.5s ease-in-out;"></div>
                        </div>
                        <div class="progress-label-container" style="font-size: 0.85rem; margin-top: 0.2rem; opacity: 0.95;">
                            <span>{remaining_text}</span>
                            <span>{status_text}</span>
                        </div>
                    </div>
                    """
                    st.markdown(html_bar, unsafe_allow_html=True)

    # --- Savings Goals Tab ---
    with tab_goals:
        col_g1, col_g2 = st.columns([1, 2])
        
        with col_g1:
            st.markdown("##### Create Savings Goal")
            g_name = st.text_input("Goal Name (e.g. Dream Vacation, Buying Car)", max_chars=40)
            g_target = st.number_input("Target Amount ($)", min_value=0.0, step=100.0, format="%.2f")
            g_current = st.number_input("Initial Saved Amount ($)", min_value=0.0, step=50.0, format="%.2f")
            g_date = st.date_input("Target Date", date.today())
            
            if st.button("Add Savings Goal", use_container_width=True):
                if not g_name.strip():
                    st.error("❌ Goal name is required.")
                elif g_target <= 0:
                    st.error("❌ Goal target amount must be positive.")
                elif g_current > g_target:
                    st.error("❌ Current savings cannot exceed the target.")
                else:
                    try:
                        db.add_goal(g_name, g_target, g_current, g_date.strftime("%Y-%m-%d"))
                        st.success(f"Savings goal for '{g_name}' added successfully!")
                        st.rerun()
                    except Exception as e:
                        st.error("❌ Failed to add goal. Name must be unique.")
                        
        with col_g2:
            st.markdown("##### Savings Goals Progress")
            df_goals = db.get_all_goals()
            
            if df_goals.empty:
                st.info("💡 Create savings goals on the left to track progress and stay motivated.")
            else:
                for idx, row in df_goals.iterrows():
                    pct = (row['current_amount'] / row['target_amount'] * 100) if row['target_amount'] > 0 else 0
                    pct = min(pct, 100.0)
                    
                    # Colors: emerald if complete, royal blue if in progress
                    bar_color = "#10b981" if pct >= 100 else "#8A2BE2"
                    status_text = "🎉 Target Completed!" if pct >= 100 else f"Target date: {row['target_date']}"
                    
                    html_goal = f"""
                    <div style="background: rgba(30, 34, 43, 0.5); border: 1px solid rgba(255,255,255,0.05); padding: 1.2rem; border-radius: 12px; margin-bottom: 1.2rem;">
                        <div class="progress-label-container">
                            <span class="label-highlight" style="font-size: 1.05rem; font-weight:600;">🏆 {row['name']}</span>
                            <span class="value-highlight">${row['current_amount']:,.2f} of ${row['target_amount']:,.2f} ({pct:.1f}%)</span>
                        </div>
                        <div style="background-color: rgba(255,255,255,0.1); border-radius: 8px; height: 12px; width: 100%; overflow: hidden; margin: 0.5rem 0;">
                            <div style="background-color: {bar_color}; width: {pct}%; height: 100%; border-radius: 8px; transition: width 0.5s ease-in-out;"></div>
                        </div>
                        <div class="progress-label-container" style="font-size: 0.85rem; margin-top: 0.2rem; color: #9CA3AF;">
                            <span>Remaining needed: ${(row['target_amount'] - row['current_amount']):,.2f}</span>
                            <span>{status_text}</span>
                        </div>
                    </div>
                    """
                    st.markdown(html_goal, unsafe_allow_html=True)
                    
                    # Quick progress adjustment slider / input inside a small expander
                    with st.expander(f"⚙️ Manage Progress for '{row['name']}'"):
                        col_up1, col_up2 = st.columns(2)
                        with col_up1:
                            new_saved = st.number_input(
                                "Update Saved Amount ($)", 
                                min_value=0.0, 
                                max_value=float(row['target_amount']), 
                                value=float(row['current_amount']), 
                                step=10.0,
                                key=f"goal_up_{row['id']}"
                            )
                            if st.button("Save Progress", key=f"btn_up_{row['id']}"):
                                db.update_goal_progress(row['id'], new_saved)
                                st.success("Progress saved.")
                                st.rerun()
                        with col_up2:
                            st.write("<div style='height: 25px;'></div>", unsafe_allow_html=True)
                            if st.button("Delete Goal", key=f"btn_del_{row['id']}"):
                                db.delete_goal(row['id'])
                                st.success("Goal deleted.")
                                st.rerun()

# ==========================================
# PAGE: SETTINGS & BACKUP
# ==========================================
elif current_page == "settings":
    st.markdown("<div class='section-header'>⚙️ System Settings & Data Backups</div>", unsafe_allow_html=True)
    
    col_s1, col_s2 = st.columns(2)
    
    with col_s1:
        st.markdown("##### 📥 Export Data")
        st.write("Keep a copy of your records offline. You can export all logged transactions to a portable CSV file.")
        
        df_exp = db.get_all_transactions()
        if df_exp.empty:
            st.info("No transaction records available to export.")
        else:
            # Generate CSV Buffer
            csv_buffer = io.StringIO()
            df_exp.to_csv(csv_buffer, index=False)
            csv_data = csv_buffer.getvalue()
            
            st.download_button(
                label="Download CSV Backups",
                data=csv_data,
                file_name=f"wealthflow_backups_{datetime.now().strftime('%Y-%m-%d')}.csv",
                mime="text/csv",
                use_container_width=True
            )
            st.success(f"Prepared {len(df_exp)} transactions for download!")

        st.markdown("<br><hr style='border-color: rgba(255,255,255,0.05);'><br>", unsafe_allow_html=True)
        
        st.markdown("##### 📤 Import Data")
        st.write("Restore logs from an exported CSV. File must contain identical header columns:")
        st.code("type, amount, category, date, payment_method, description", language="text")
        
        uploaded_file = st.file_uploader("Upload CSV Backup File", type=["csv"])
        if uploaded_file is not None:
            try:
                import_df = pd.read_csv(uploaded_file)
                if st.button("Confirm and Load Data", use_container_width=True):
                    db.import_csv(import_df)
                    st.success("✅ CSV records imported successfully!")
                    st.rerun()
            except Exception as e:
                st.error(f"❌ Import failed. Verify file structure and details. Error: {e}")

    with col_s2:
        st.markdown("##### 🚨 Database Reset")
        st.write("Danger Zone: This action wipes clean all transactions, category budgets, and savings goals from your SQLite system database.")
        
        confirm_chk = st.checkbox("Confirm: I acknowledge that this operation is irreversible and all data will be lost.")
        if confirm_chk:
            if st.button("Delete All Database Data", type="primary", use_container_width=True):
                db.clear_database()
                st.success("🔥 Complete system database reset finished successfully!")
                st.balloons()
                st.rerun()
        else:
            st.button("Delete All Database Data", type="primary", use_container_width=True, disabled=True)
            
        st.markdown("<br><hr style='border-color: rgba(255,255,255,0.05);'><br>", unsafe_allow_html=True)
        st.markdown("##### ℹ️ System Status")
        st.write("💻 **Python Runtime:** 3.14")
        st.write("📦 **Engine Storage:** SQLite 3")
        st.write("🎨 **Theme Framework:** Custom CSS Injection & Streamlit config")
        st.write("🚀 **Visual Rendering Engine:** Plotly Graphing Objects")

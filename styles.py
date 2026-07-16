import streamlit as st

def apply_styles():
    """Applies custom CSS to make the Streamlit interface look premium, modern, and vibrant."""
    
    st.markdown("""
        <style>
        /* Import premium font */
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap');
        
        html, body, [class*="css"], .stApp {
            font-family: 'Outfit', sans-serif;
        }
        
        /* Gradient Title Header */
        .main-title {
            font-size: 3rem;
            font-weight: 700;
            background: linear-gradient(135deg, #a855f7 0%, #3b82f6 50%, #10b981 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            text-align: center;
            margin-bottom: 2rem;
            filter: drop-shadow(0px 4px 10px rgba(138, 43, 226, 0.15));
        }
        
        .sub-title {
            text-align: center;
            font-size: 1.1rem;
            color: #9CA3AF;
            margin-top: -1.5rem;
            margin-bottom: 3rem;
        }
        
        /* Metric Card Grid & Design */
        .metric-container {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1-fraction));
            gap: 1.5rem;
            margin-bottom: 2.5rem;
        }
        
        .metric-card {
            background: rgba(30, 34, 43, 0.6);
            border-radius: 16px;
            padding: 1.5rem;
            border: 1px solid rgba(255, 255, 255, 0.05);
            box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
            backdrop-filter: blur(8px);
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            position: relative;
            overflow: hidden;
        }
        
        .metric-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 12px 40px 0 rgba(138, 43, 226, 0.2);
            border-color: rgba(138, 43, 226, 0.3);
        }
        
        /* Card Glowing Borders */
        .card-income {
            border-left: 5px solid #10b981;
        }
        .card-income:hover {
            border-color: #10b981;
            box-shadow: 0 12px 40px 0 rgba(16, 185, 129, 0.2);
        }
        
        .card-expense {
            border-left: 5px solid #ef4444;
        }
        .card-expense:hover {
            border-color: #ef4444;
            box-shadow: 0 12px 40px 0 rgba(239, 68, 68, 0.2);
        }
        
        .card-balance {
            border-left: 5px solid #3b82f6;
        }
        .card-balance:hover {
            border-color: #3b82f6;
            box-shadow: 0 12px 40px 0 rgba(59, 130, 246, 0.2);
        }
        
        .card-savings {
            border-left: 5px solid #eab308;
        }
        .card-savings:hover {
            border-color: #eab308;
            box-shadow: 0 12px 40px 0 rgba(234, 179, 8, 0.2);
        }
        
        /* Text styling inside cards */
        .metric-label {
            font-size: 0.95rem;
            color: #9CA3AF;
            font-weight: 500;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin-bottom: 0.5rem;
        }
        
        .metric-value {
            font-size: 1.85rem;
            font-weight: 700;
            color: #FAFAFA;
        }
        
        .metric-trend {
            font-size: 0.85rem;
            margin-top: 0.5rem;
            font-weight: 500;
        }
        .trend-up { color: #10b981; }
        .trend-down { color: #ef4444; }
        .trend-neutral { color: #9CA3AF; }
        
        /* Section Header Divider Line */
        .section-header {
            font-size: 1.5rem;
            font-weight: 600;
            margin-top: 2rem;
            margin-bottom: 1rem;
            color: #ECECF1;
            border-bottom: 1.5px solid rgba(255, 255, 255, 0.08);
            padding-bottom: 0.4rem;
        }
        
        /* Sidebar styling additions */
        .sidebar-header {
            text-align: center;
            padding: 1rem 0;
        }
        
        .sidebar-logo {
            font-size: 3rem;
            filter: drop-shadow(0 0 10px rgba(138, 43, 226, 0.6));
            margin-bottom: 0.5rem;
        }
        
        /* Styled alerts */
        .budget-alert {
            background-color: rgba(239, 68, 68, 0.15);
            border: 1px solid rgba(239, 68, 68, 0.3);
            color: #f87171;
            padding: 1rem;
            border-radius: 10px;
            margin-bottom: 1.5rem;
            font-weight: 500;
        }
        
        .budget-warning {
            background-color: rgba(234, 179, 8, 0.15);
            border: 1px solid rgba(234, 179, 8, 0.3);
            color: #fbbf24;
            padding: 1rem;
            border-radius: 10px;
            margin-bottom: 1.5rem;
            font-weight: 500;
        }
        
        .budget-safe {
            background-color: rgba(16, 185, 129, 0.15);
            border: 1px solid rgba(16, 185, 129, 0.3);
            color: #34d399;
            padding: 1rem;
            border-radius: 10px;
            margin-bottom: 1.5rem;
            font-weight: 500;
        }
        
        /* Custom progress bar wrapper */
        .progress-wrapper {
            margin-bottom: 1.2rem;
        }
        
        .progress-label-container {
            display: flex;
            justify-content: space-between;
            font-size: 0.9rem;
            margin-bottom: 0.3rem;
            font-weight: 500;
        }
        
        /* Highlight labels and numbers */
        .label-highlight {
            color: #ECECF1;
        }
        
        .value-highlight {
            font-weight: 600;
        }
        
        </style>
    """, unsafe_allow_html=True)

def render_metric_card(label, value, trend_text="", trend_class="trend-neutral", card_class=""):
    """Generates the HTML for a styled dashboard metric card."""
    html = f"""
    <div class="metric-card {card_class}">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-trend {trend_class}">{trend_text}</div>
    </div>
    """
    return html

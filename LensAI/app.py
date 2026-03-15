import streamlit as st
import sqlite3
import pandas as pd
import random
from datetime import datetime

# Set Up Page Configuration
st.set_page_config(
    page_title="LaunchLens AI | Predictor",
    page_icon="🚀",
    layout="wide"
)

# -------------------------------------------------------------
# Database Setup
# -------------------------------------------------------------
DB_NAME = "launchlens.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS product_predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT NOT NULL,
            category TEXT,
            price REAL,
            marketing_budget REAL,
            competition_level TEXT,
            success_probability REAL,
            risk_level TEXT,
            market_score REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def save_prediction(name, category, price, budget, competition, success_prob, risk_level, market_score):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        INSERT INTO product_predictions 
        (product_name, category, price, marketing_budget, competition_level, success_probability, risk_level, market_score)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (name, category, price, budget, competition, success_prob, risk_level, market_score))
    conn.commit()
    conn.close()

def load_predictions():
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query("SELECT * FROM product_predictions ORDER BY created_at DESC", conn)
    conn.close()
    return df

# Initialize Database on Start
init_db()

# -------------------------------------------------------------
# State Management
# -------------------------------------------------------------
if 'current_view' not in st.session_state:
    st.session_state.current_view = "Dashboard"

if 'latest_prediction' not in st.session_state:
    st.session_state.latest_prediction = None

# Navigation Function
def change_view(view_name):
    st.session_state.current_view = view_name

# -------------------------------------------------------------
# Sidebar Navigation
# -------------------------------------------------------------
st.sidebar.title("🚀 LaunchLens AI")
st.sidebar.markdown("---")

menu = st.sidebar.radio(
    "Navigation",
    ["Dashboard Tools", "Previous Predictions"],
    index=0 if st.session_state.current_view in ["Dashboard", "Detailed Report"] else 1
)

if menu == "Previous Predictions":
    change_view("Previous Predictions")
elif st.session_state.current_view == "Previous Predictions":
    change_view("Dashboard")


# -------------------------------------------------------------
# Helper Functions
# -------------------------------------------------------------
def mock_predict(price, budget, category):
    # Beginner friendly mock calculation
    base_prob = 0.5
    if category == "Mobile Devices":
        base_prob += 0.1
    elif category == "Electronic Gadget":
        base_prob += 0.05
    
    # Budget helper
    if budget > 100:
        base_prob += 0.15
    elif budget > 50:
        base_prob += 0.05
    
    # Random variance
    base_prob += random.uniform(-0.1, 0.2)
    
    # Clamp to 0-1
    base_prob = max(0.1, min(0.95, base_prob))
    
    score = base_prob * 10
    
    if base_prob > 0.7:
        risk = "Low"
    elif base_prob > 0.4:
        risk = "Medium"
    else:
        risk = "High"
    
    return round(base_prob * 100, 1), risk, round(score, 1)

def get_recommendations(prob_pct, risk, budget):
    recs = []
    
    # Rule 1
    if risk == "High":
        recs.append("Conduct a softer launch or closed beta to gather more market feedback before full release.")
    else:
        recs.append("Proceed with the primary launch strategy, market conditions appear favorable.")
    
    # Rule 2
    if budget < 50:
        recs.append("Budget is quite limited. Consider heavily focusing on organic social media and influencer partnerships over paid ads.")
    else:
        recs.append("Allocate the healthy budget towards a balanced mix of targeted ads and highly visible PR campaigns.")
        
    # Rule 3
    if prob_pct > 75:
        recs.append("Demand looks high. Ensure your supply chain and customer support are ready to handle increased early volume.")
    else:
        recs.append("Focus heavily on defining your Unique Selling Proposition (USP) to stand out against moderate competition.")
        
    return recs

# -------------------------------------------------------------
# Main Dashboard View
# -------------------------------------------------------------
if st.session_state.current_view == "Dashboard":
    st.title("Product Prediction Dashboard")
    st.write("Enter your product details to generate an AI launch prediction.")
    
    # Input Layout
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.subheader("Product Details")
        
        with st.form("prediction_form"):
            prod_name = st.text_input("Product Name", "e.g. UltraPhone X")
            prod_cat = st.selectbox("Category", ["Mobile Devices", "Electronic Gadget", "Fashion Accessoy", "Software Tool"])
            prod_price = st.number_input("Retail Price ($)", min_value=1.0, value=299.0)
            mark_budget = st.slider("Marketing Budget ($K)", 5, 500, 50)
            comp_level = st.select_slider("Competition Intensity", ["Low", "Moderate", "High"])
            
            # Simple Extra Features
            st.markdown("##### Key Features")
            feat_premium = st.checkbox("Premium Build Materials")
            feat_innovative = st.checkbox("First-to-Market Technology")
            
            submitted = st.form_submit_button("Predict Launch Success 🚀")
            
            if submitted:
                prob, risk, score = mock_predict(prod_price, mark_budget, prod_cat)
                
                # Save to DB
                save_prediction(prod_name, prod_cat, prod_price, mark_budget, comp_level, prob, risk, score)
                
                st.session_state.latest_prediction = {
                    "Name": prod_name,
                    "Category": prod_cat,
                    "Price": prod_price,
                    "Budget": mark_budget,
                    "Competition": comp_level,
                    "Probability": prob,
                    "Risk": risk,
                    "Score": score
                }
                
                st.success("Prediction Generated and Saved to Database!")
                
    with col2:
        if st.session_state.latest_prediction:
            st.subheader("Quick Results Overview")
            
            res = st.session_state.latest_prediction
            
            mc1, mc2, mc3 = st.columns(3)
            mc1.metric("Success Probability", f"{res['Probability']}%")
            mc2.metric("Market Viability", f"{res['Score']} / 10")
            
            risk_color = "green" if res['Risk'] == "Low" else "orange" if res['Risk'] == "Medium" else "red"
            mc3.markdown(f"**Risk Level:** <span style='color:{risk_color}; font-size:24px;'>{res['Risk']}</span>", unsafe_allow_html=True)
            
            st.markdown("---")
            if st.button("View Detailed Report 📄", type="primary"):
                change_view("Detailed Report")
                st.rerun()
                
        else:
            st.info("Fill out the form on the left and click 'Predict Launch Success' to see results here.")


# -------------------------------------------------------------
# Detailed Report View
# -------------------------------------------------------------
elif st.session_state.current_view == "Detailed Report":
    
    if st.button("← Back to Dashboard"):
        change_view("Dashboard")
        st.rerun()
        
    st.title("Detailed Market Report 📊")
    
    if not st.session_state.latest_prediction:
        st.warning("No prediction found. Please generate one first.")
    else:
        res = st.session_state.latest_prediction
        
        st.markdown(f"### Report for: **{res['Name']}**")
        st.markdown("---")
        
        # Grid Layout
        r_col1, r_col2 = st.columns([1, 1])
        
        with r_col1:
            st.subheader("📦 Product Summary")
            st.write(f"- **Product Category:** {res['Category']}")
            st.write(f"- **Retail Price:** ${res['Price']:,.2f}")
            st.write(f"- **Marketing Budget:** ${res['Budget']}K")
            st.write(f"- **Competition Level:** {res['Competition']}")
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            st.subheader("⚙️ Product Features")
            st.info("Feature analysis is heavily weighted towards Category standards. (e.g. Battery, Camera, Design Quality)")
            st.progress(0.85, text="Feature Viability Score")
            
        with r_col2:
            st.subheader("📈 Prediction Results")
            st.metric("Probability of Success", f"{res['Probability']}%")
            st.metric("Overall Market Score", f"{res['Score']} / 10.0")
            st.metric("Computed Risk Level", res['Risk'])
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            st.subheader("🌍 Market Analysis")
            m_col1, m_col2 = st.columns(2)
            m_col1.metric("Search Demand", "High ↗")
            m_col2.metric("Sentiment Score", "Positive :)")
            
        st.markdown("---")
        st.subheader("💡 Top 3 Recommendations")
        
        recs = get_recommendations(res['Probability'], res['Risk'], res['Budget'])
        for i, rec in enumerate(recs):
            st.success(f"**{i+1}.** {rec}")


# -------------------------------------------------------------
# Previous Predictions View
# -------------------------------------------------------------
elif st.session_state.current_view == "Previous Predictions":
    st.title("Previous Predictions History 🗄️")
    st.write("Browse past product analysis results stored in the SQLite database.")
    
    df = load_predictions()
    
    if df.empty:
        st.info("No predictions found in the database. Go to the Dashboard to create one.")
    else:
        st.dataframe(
            df[['created_at', 'product_name', 'category', 'success_probability', 'risk_level', 'market_score', 'marketing_budget']],
            use_container_width=True,
            hide_index=True
        )

import streamlit as st
import pandas as pd
import joblib
import plotly.express as px

# --- 1. Page Configuration ---
st.set_page_config(
    page_title="Logistics & Inventory Dashboard",
    page_icon="🚚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- 2. Data Loading Functions (Cached) ---
@st.cache_data
def load_data():
    """
    Loads the single, pre-processed analysis file.
    All merging is now done in main_analysis.py.
    """
    try:
        # Load the main analysis file (which now includes Total_Cost)
        df = pd.read_csv("warehouse_delivery_analysis.csv")
        return df
    
    except FileNotFoundError as e:
        st.error(f"Error loading data: {e}. Please ensure you have run 'main_analysis.py' to create 'warehouse_delivery_analysis.csv'.")
        return None

@st.cache_resource
def load_model_and_cols():
    """Loads the saved model and column list."""
    try:
        model = joblib.load("rf_model.joblib")
        columns = joblib.load("model_columns.joblib")
        return model, columns
    except FileNotFoundError:
        return None, None

# --- 3. Sidebar Navigation ---
st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to:", [
    "KPI Dashboard", 
    "Inventory-Delay Analysis", 
    "Delay Driver Analysis", 
    "Risk Simulator"
])

# --- 4. Main App Logic ---
st.title("🚚 Warehouse-Delay Risk Analyzer")

main_df = load_data()
model, model_columns = load_model_and_cols()

if main_df is None or model is None:
    st.error("❌ **Error:** Critical files are missing!")
    st.info("Please run `main_analysis.py` first to generate the necessary model (`rf_model.joblib`) and data (`warehouse_delivery_analysis.csv`) files.")
else:
    # --- THIS IS THE FIX ---
    # Prepare data and calculations used on MULTIPLE pages
    analysis_df = main_df.dropna(subset=['Warehouse_ID']).copy()
    ghost_df = main_df[main_df['Warehouse_ID'].isnull()].copy()
    
    # Calculate global KPIs
    overall_delay_rate = analysis_df['Is_Delayed'].mean()
    ghost_orders_count = len(ghost_df)
    ghost_delay_rate = ghost_df['Is_Delayed'].mean()
    # -----------------------
    
    
    # --- PAGE 1: KPI Dashboard ---
    if page == "KPI Dashboard":
        st.header("Key Performance Indicators (KPIs)")
        
        # Calculate KPIs for THIS page
        total_orders = len(analysis_df)

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Valid Orders", f"{total_orders:,}")
        col2.metric("Overall Delay Rate", f"{overall_delay_rate:.2%}")
        col3.metric("Ghost Inventory Orders", f"{ghost_orders_count:,}", 
                     help="Orders with no matching inventory record.")
        col4.metric("Ghost Order Delay Rate", f"{ghost_delay_rate:.2%}",
                     delta=f"{(ghost_delay_rate - overall_delay_rate):.2%} vs. Overall", 
                     delta_color="inverse")
        
        st.markdown("---")
        
        row1_col1, row1_col2 = st.columns(2)
        row2_col1, row2_col2 = st.columns(2)
        
        with row1_col1:
            st.subheader("Delay Rate by Carrier")
            carrier_delay = analysis_df.groupby('Carrier')['Is_Delayed'].mean().sort_values(ascending=False)
            fig_carrier = px.bar(carrier_delay, 
                                 y=carrier_delay.values, 
                                 x=carrier_delay.index,
                                 title="Delay Rate by Carrier",
                                 labels={'y': 'Delay Rate', 'x': 'Carrier'},
                                 color=carrier_delay.values,
                                 color_continuous_scale='Reds')
            fig_carrier.update_layout(yaxis_tickformat=".0%")
            st.plotly_chart(fig_carrier, use_container_width=True)

        with row1_col2:
            st.subheader("Delay Rate by Origin")
            origin_delay = analysis_df.groupby('Origin')['Is_Delayed'].mean().sort_values(ascending=False)
            fig_origin = px.bar(origin_delay, 
                                y=origin_delay.values, 
                                x=origin_delay.index,
                                title="Delay Rate by Origin Warehouse",
                                labels={'y': 'Delay Rate', 'x': 'Origin'},
                                color=origin_delay.values,
                                color_continuous_scale='Oranges')
            fig_origin.update_layout(yaxis_tickformat=".0%")
            st.plotly_chart(fig_origin, use_container_width=True)

        with row2_col1:
            st.subheader("Avg. Customer Rating by Delay")
            if 'Customer_Rating' in analysis_df.columns:
                rating_delay = analysis_df.groupby('Delivery_Status')['Customer_Rating'].mean().sort_values()
                fig_rating = px.bar(rating_delay, 
                                    y=rating_delay.values, 
                                    x=rating_delay.index,
                                    title="Average Rating by Delivery Status",
                                    labels={'y': 'Average Rating (1-5)', 'x': 'Delivery Status'},
                                    color=rating_delay.values,
                                    color_continuous_scale='RdYlGn',
                                    text=rating_delay.values)
                
                fig_rating.update_layout(yaxis_range=[1,5])
                fig_rating.update_traces(texttemplate='%.2f', textposition='outside')
                
                st.plotly_chart(fig_rating, use_container_width=True)
            else:
                st.warning("`Customer_Rating` column not found.")

        with row2_col2:
            st.subheader("Delivery Cost vs. Delivery Time")
            if 'Total_Cost' in main_df.columns:
                cost_time_df = main_df.dropna(subset=['Total_Cost', 'Actual_Delivery_Days'])
                fig_cost = px.scatter(cost_time_df, 
                                      x="Actual_Delivery_Days", 
                                      y="Total_Cost",
                                      color="Delivery_Status",
                                      title="Delivery Cost vs. Actual Delivery Days",
                                      labels={'Actual_Delivery_Days': 'Delivery Days', 'Total_Cost': 'Total Cost (INR)'},
                                      color_discrete_map={
                                          'On-Time': 'green',
                                          'Slightly-Delayed': 'orange',
                                          'Severely-Delayed': 'red'
                                      },
                                      hover_data=['Order_ID', 'Carrier'])
                st.plotly_chart(fig_cost, use_container_width=True)
            else:
                st.warning("**`Total_Cost` column not found.** Please re-run `main_analysis.py` to add this data.")

    
    elif page == "Inventory-Delay Analysis":
        st.header("Finding 1: The 'Ghost Inventory' Problem")
        # --- THIS LINE IS NOW FIXED ---
        st.warning(f"**{len(ghost_df)} orders ({ghost_orders_count / len(main_df):.1%}) had no matching inventory record.** This group's delay rate was a massive **{ghost_delay_rate:.2%}**.")
        with st.expander("View 'Ghost Inventory' Orders"):
            st.dataframe(ghost_df[['Order_ID', 'Order_Date', 'Origin', 'Product_Category', 'Delivery_Status', 'Is_Delayed']])
        
        st.header("Finding 2: 'Low Stock' vs. 'Normal Stock'")
        st.info("Our hypothesis was that 'Low Stock' items would be delayed more. **The data shows the opposite.**")
        delay_by_stock_level = analysis_df.groupby('Is_Low_Stock')['Is_Delayed'].mean().reset_index()
        delay_by_stock_level['Is_Low_Stock'] = delay_by_stock_level['Is_Low_Stock'].map({0: 'Normal Stock', 1: 'Low Stock'})
        fig_stock = px.bar(delay_by_stock_level, 
                           x='Is_Low_Stock', y='Is_Delayed', color='Is_Low_Stock',
                           color_discrete_map={'Normal Stock': 'green', 'Low Stock': 'red'},
                           title="Delay Rate: Normal Stock vs. Low Stock",
                           labels={'Is_Delayed': 'Delay Rate', 'Is_Low_Stock': 'Stock Status'},
                           text=delay_by_stock_level['Is_Delayed'].apply(lambda x: f'{x:.2%}'))
        fig_stock.update_layout(yaxis_tickformat=".0%")
        st.plotly_chart(fig_stock, use_container_width=True)
        st.markdown("This suggests the team manages *known* low stock well. The real risk is complacency.")

    elif page == "Delay Driver Analysis":
        st.header("What *Actually* Predicts Delays?")
        st.info("A RandomForest machine learning model was trained to identify the most important factors for predicting a delay.")
        importances = model.feature_importances_
        feature_importance_df = pd.DataFrame({'Feature': model_columns, 'Importance': importances})
        feature_importance_df = feature_importance_df.sort_values(by='Importance', ascending=False)
        fig_features = px.bar(feature_importance_df.head(10), 
                              x='Importance', y='Feature', orientation='h',
                              title="Top 10 Features Predicting Delays",
                              color='Importance', color_continuous_scale='Viridis')
        fig_features.update_layout(yaxis=dict(autorange="reversed"))
        st.plotly_chart(fig_features, use_container_width=True)
        st.markdown(
            """
            **Key Takeaways:**
            1.  **Inventory *Numbers* Matter:** `Reorder_Level` and `Current_Stock_Units` are top predictors.
            2.  **Cost & Operations Matter:** `Total_Cost` and `Carrier` are major drivers.
            3.  **The "Low Stock" *Flag* is Irrelevant:** The simple `Is_Low_Stock` flag is not a top 10 predictor.
            """
        )
    
    elif page == "Risk Simulator":
        st.header("What-If? Delay Risk Simulator")
        st.markdown("Use the top features from the model to get a real-time risk score.")
        
        carrier_options = analysis_df['Carrier'].unique().tolist()
        priority_options = analysis_df['Priority'].unique().tolist()
        origin_options = analysis_df['Origin'].unique().tolist()
        segment_options = analysis_df['Customer_Segment'].unique().tolist()

        with st.form("simulator_form"):
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("Inventory Features")
                current_stock = st.number_input("Current Stock Units", min_value=0, value=150)
                reorder_level = st.number_input("Reorder Level", min_value=0, value=100)
                total_cost = st.number_input("Estimated Total Cost (INR)", min_value=0.0, value=450.0, step=50.0)
            
            with col2:
                st.subheader("Logistics Features")
                carrier = st.selectbox("Carrier", options=carrier_options)
                priority = st.selectbox("Priority", options=priority_options)
                origin = st.selectbox("Origin", options=origin_options)
                customer_segment = st.selectbox("Customer Segment", options=segment_options)

            submitted = st.form_submit_button("Calculate Delay Risk")

        if submitted:
            is_low_stock = 1 if current_stock < reorder_level else 0
            
            input_data = {
                'Current_Stock_Units': [current_stock],
                'Reorder_Level': [reorder_level],
                'Is_Low_Stock': [is_low_stock],
                'Carrier': [carrier],
                'Priority': [priority],
                'Origin': [origin],
                'Customer_Segment': [customer_segment],
                'Total_Cost': [total_cost]
            }
            input_df = pd.DataFrame(input_data)
            input_encoded = pd.get_dummies(input_df)
            input_aligned = input_encoded.reindex(columns=model_columns, fill_value=0)
            
            try:
                prediction_proba = model.predict_proba(input_aligned)
                delay_risk = prediction_proba[0][1]
                
                st.subheader("Prediction Result")
                delta_val = delay_risk - overall_delay_rate
                st.metric(
                    label="Predicted Delay Risk",
                    value=f"{delay_risk:.1%}",
                    delta=f"{delta_val:+.1%} vs. average",
                    delta_color="inverse"
                )
                
                if delay_risk > 0.6:
                    st.error("🔴 **High Risk:** Recommend reviewing Carrier or Priority level.")
                elif delay_risk > 0.4:
                    st.warning("🟠 **Medium Risk:** Monitor this order closely.")
                else:
                    st.success("🟢 **Low Risk:** No immediate action needed.")
            
            except Exception as e:
                st.error(f"An error occurred during prediction: {e}")
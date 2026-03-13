import os
import pandas as pd
import streamlit as st
from supabase import create_client, ClientOptions
from dotenv import load_dotenv

# Initialize Supabase client
@st.cache_resource
def init_supabase():
    # Load .env from the notebook directory where it resides
    env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'notebook', '.env')
    load_dotenv(dotenv_path=env_path)
    
    url = os.environ.get("SUPABASE_URL")
    key = os.environ.get("SUPABASE_KEY")
    if not url or not key:
        st.error("Supabase URL and Key must be set in the .env file")
        st.stop()
        
    return create_client(url, key, options=ClientOptions(schema="capstone"))

@st.cache_data(ttl=3600)
def load_table(table_name):
    supabase = init_supabase()
    all_data = []
    offset = 0
    limit = 1000
    while True:
        res = supabase.table(table_name).select("*").range(offset, offset + limit - 1).execute()
        data = res.data
        if not data:
            break
        all_data.extend(data)
        if len(data) < limit:
            break
        offset += limit
    return pd.DataFrame(all_data)

@st.cache_data(ttl=3600)
def load_all_data():
    dim_product  = load_table('dim_product')
    dim_vendor   = load_table('dim_vendor')
    dim_source   = load_table('dim_source')
    
    purchases = load_table('fact_purchase_line')
    market    = load_table('fact_market_price')
    
    # Process dates
    purchases["date_id"] = pd.to_datetime(purchases["date_id"])
    market["date_id"] = pd.to_datetime(market["date_id"])
    
    # Enrich purchases with dimensions
    purchases = purchases.merge(dim_product[['product_id', 'product_name', 'category']], on='product_id', how='left')
    purchases = purchases.merge(dim_vendor[['vendor_id', 'vendor_name', 'vendor_type']], on='vendor_id', how='left')
    
    # Clean up and extract flags from `anomaly_flags`
    purchases['anomaly_flags'] = purchases['anomaly_flags'].fillna('')
    purchases['is_historical_anom'] = purchases['anomaly_flags'].str.contains('Historical', na=False, case=False)
    # Stricter word-boundary match for 'Market' and 'ML Forecast'
    purchases['is_market_anom']     = purchases['anomaly_flags'].str.contains(r'\bMarket\b', na=False, case=False, regex=True)
    purchases['is_ml_anom']         = purchases['anomaly_flags'].str.contains(r'\bML Forecast\b', na=False, case=False, regex=True)
    
    # Calculate an 'is_any_anom' column for easier filtering
    purchases['is_any_anom'] = purchases['is_historical_anom'] | purchases['is_market_anom'] | purchases['is_ml_anom']
    
    # Enrich market with dimensions
    market = market.merge(dim_product[['product_id', 'product_name', 'category']], on='product_id', how='left')
    market = market.merge(dim_source[['source_id', 'source_name', 'source_type']], on='source_id', how='left')
    
    # Load ML forecasts from static JSON
    ml_forecasts = {}
    json_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'ml_forecasts.json')
    if os.path.exists(json_path):
        import json
        with open(json_path, 'r') as f:
            ml_forecasts = json.load(f)
    
    return dim_product, dim_vendor, dim_source, purchases, market, ml_forecasts
# bust cache

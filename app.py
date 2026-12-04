import streamlit as st
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="PhonePe Pulse Analytics",
    page_icon="📱",
    layout="wide"
)

# --------------------------------------------------
# 2. DASHBOARD TITLE
# --------------------------------------------------

st.title("📱 PhonePe Pulse Analytics Dashboard")

st.markdown("""
Explore digital payment trends across Indian states,
transaction categories, quarters, and device brands.
""")

st.divider()

# --------------------------------------------------
# 3. LOAD CLEANED DATA
# --------------------------------------------------

DATA_DIR = Path(__file__).parent / "cleaned_data"


@st.cache_data
def load_data():
    data = {
        "Aggregated Transactions": pd.read_csv(
            DATA_DIR / "aggregated_transaction.csv"
        ),
        "Aggregated Users": pd.read_csv(
            DATA_DIR / "aggregated_user.csv"
        ),
        "Map Transactions": pd.read_csv(
            DATA_DIR / "map_transaction.csv"
        ),
        "Map Users": pd.read_csv(
            DATA_DIR / "map_user.csv"
        ),
        "Top Transactions": pd.read_csv(
            DATA_DIR / "top_transaction.csv"
        ),
        "Top Users": pd.read_csv(
            DATA_DIR / "top_user.csv"
        ),
    }
    return data


try:
    data = load_data()
    agg_txn = data["Aggregated Transactions"]
    agg_user = data["Aggregated Users"]

except Exception as e:
    st.error(f"Unable to load the cleaned datasets: {e}")
    st.stop()

# --------------------------------------------------
# 4. SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.header("🔎 Dashboard Filters")

years = sorted(agg_txn["year"].dropna().unique())
quarters = sorted(agg_txn["quarter"].dropna().unique())
states = sorted(agg_txn["states"].dropna().unique())
categories = sorted(agg_txn["trans_type"].dropna().unique())

selected_years = st.sidebar.multiselect(
    "Select Year",
    years,
    default=years
)

selected_quarters = st.sidebar.multiselect(
    "Select Quarter",
    quarters,
    default=quarters
)

selected_states = st.sidebar.multiselect(
    "Select State",
    states,
    default=states
)

selected_categories = st.sidebar.multiselect(
    "Select Transaction Category",
    categories,
    default=categories
)

# --------------------------------------------------
# 5. FILTER TRANSACTION DATA
# --------------------------------------------------

filtered_txn = agg_txn[
    agg_txn["year"].isin(selected_years)
    & agg_txn["quarter"].isin(selected_quarters)
    & agg_txn["states"].isin(selected_states)
    & agg_txn["trans_type"].isin(selected_categories)
].copy()

# --------------------------------------------------
# 6. KEY PERFORMANCE INDICATORS
# --------------------------------------------------

st.subheader("📊 Key Performance Indicators")

total_transactions = filtered_txn["trans_counts"].sum()
total_transaction_value = filtered_txn["amount"].sum()

if total_transactions > 0:
    average_value = total_transaction_value / total_transactions
else:
    average_value = 0

col1, col2, col3 = st.columns(3)

col1.metric(
    "Transaction Count",
    f"{total_transactions:,.0f}"
)

col2.metric(
    "Transaction Value (dataset units)",
    f"{total_transaction_value:,.2f}"
)

col3.metric(
    "Average Value per Transaction",
    f"{average_value:,.2f}"
)

st.caption(
    "KPIs reflect the selected filters. "
    "Transaction value units should be verified before "
    "interpreting the values as a specific currency."
)

st.divider()

# --------------------------------------------------
# 7. TRANSACTION CATEGORY ANALYSIS
# --------------------------------------------------

st.subheader("💳 Transaction Category Analysis")

if filtered_txn.empty:
    st.warning("No data matches your selected filters.")
else:
    category_summary = (
        filtered_txn.groupby("trans_type", as_index=False)
        .agg(
            Transaction_Count=("trans_counts", "sum"),
            Transaction_Value=("amount", "sum")
        )
    )

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Transactions by Category**")
        st.bar_chart(
            category_summary,
            x="trans_type",
            y="Transaction_Count"
        )

    with col2:
        st.markdown("**Transaction Value by Category**")
        st.bar_chart(
            category_summary,
            x="trans_type",
            y="Transaction_Value"
        )

# --------------------------------------------------
# 8. STATE-WISE ANALYSIS
# --------------------------------------------------

st.subheader("🗺️ State-wise Transaction Analysis")

if not filtered_txn.empty:
    state_summary = (
        filtered_txn.groupby("states", as_index=False)
        .agg(
            Transaction_Count=("trans_counts", "sum"),
            Transaction_Value=("amount", "sum")
        )
        .sort_values("Transaction_Value", ascending=False)
    )

    st.markdown("**Top 10 States by Transaction Value**")

    st.bar_chart(
        state_summary.head(10),
        x="states",
        y="Transaction_Value"
    )

    st.markdown("**State Summary Table**")

    st.dataframe(
        state_summary,
        use_container_width=True,
        hide_index=True
    )
# --------------------------------------------------
# --------------------------------------------------
# 8A. INTERACTIVE INDIA STATE MAP
# --------------------------------------------------

import json
import plotly.express as px

st.subheader("🗺️ Interactive India Transaction Map")

GEOJSON_PATH = Path(__file__).parent / "india_states.geojson"

if not GEOJSON_PATH.exists():
    st.error("india_states.geojson was not found in the project folder.")
else:
    with open(GEOJSON_PATH, "r", encoding="utf-8") as file:
        india_geojson = json.load(file)

    map_data = (
        filtered_txn.groupby("states", as_index=False)
        .agg(
            Transaction_Count=("trans_counts", "sum"),
            Transaction_Value=("amount", "sum")
        )
    )

    # Convert dataset state names into standard state names.
    state_names = {
        "andhra-pradesh": "Andhra Pradesh",
        "arunachal-pradesh": "Arunachal Pradesh",
        "assam": "Assam",
        "bihar": "Bihar",
        "chhattisgarh": "Chhattisgarh",
        "goa": "Goa",
        "gujarat": "Gujarat",
        "haryana": "Haryana",
        "himachal-pradesh": "Himachal Pradesh",
        "jharkhand": "Jharkhand",
        "karnataka": "Karnataka",
        "kerala": "Kerala",
        "madhya-pradesh": "Madhya Pradesh",
        "maharashtra": "Maharashtra",
        "manipur": "Manipur",
        "meghalaya": "Meghalaya",
        "mizoram": "Mizoram",
        "nagaland": "Nagaland",
        "odisha": "Odisha",
        "punjab": "Punjab",
        "rajasthan": "Rajasthan",
        "sikkim": "Sikkim",
        "tamil-nadu": "Tamil Nadu",
        "telangana": "Telangana",
        "tripura": "Tripura",
        "uttar-pradesh": "Uttar Pradesh",
        "uttarakhand": "Uttarakhand",
        "west-bengal": "West Bengal",
        "delhi": "Delhi",
        "puducherry": "Puducherry",
        "chandigarh": "Chandigarh",
        "andaman-&-nicobar-islands": "Andaman and Nicobar Islands",
        "dadra-&-nagar-haveli-&-daman-&-diu":
            "Dadra and Nagar Haveli and Daman and Diu",
        "jammu-&-kashmir": "Jammu and Kashmir",
        "ladakh": "Ladakh",
        "lakshadweep": "Lakshadweep"
    }

    map_data["State"] = map_data["states"].map(state_names)

    map_metric = st.selectbox(
        "Select map metric",
        ["Transaction_Count", "Transaction_Value"],
        format_func=lambda x: {
            "Transaction_Count": "Transaction Count",
            "Transaction_Value": "Transaction Value"
        }[x],
        key="india_map_metric"
    )

    # Match each GeoJSON feature to its state name.
    geojson_state_key = st.text_input(
        "GeoJSON state-name property",
        value="NAME_1",
        help=(
            "This is the property inside each GeoJSON feature "
            "that contains its state name."
        )
    )

    state_property_values = [
        feature.get("properties", {}).get(geojson_state_key)
        for feature in india_geojson.get("features", [])
    ]

    available_names = {
        str(name).strip().casefold()
        for name in state_property_values
        if name
    }

    # Normalize state names for matching.
    map_data["state_key"] = (
        map_data["State"].str.strip().str.casefold()
    )

    matched_data = map_data[
        map_data["state_key"].isin(available_names)
    ].copy()

    if matched_data.empty:
        st.warning(
            "No state names matched the GeoJSON file. "
            "We need to check the GeoJSON property names before "
            "the map can display data."
        )

        st.write("Sample GeoJSON state names:")
        st.write(sorted(available_names)[:15])

        st.write("State names from your dataset:")
        st.write(sorted(map_data["State"].dropna().tolist()))

    else:
        fig_map = px.choropleth(
            matched_data,
            geojson=india_geojson,
            locations="State",
            featureidkey=f"properties.{geojson_state_key}",
            color=map_metric,
            hover_name="State",
            hover_data={
                "Transaction_Count": ":,.0f",
                "Transaction_Value": ":,.2f"
            },
            color_continuous_scale="Purples",
            title="PhonePe Transactions Across Indian States"
        )

        fig_map.update_geos(
            fitbounds="locations",
            visible=False
        )

        fig_map.update_layout(
            height=650,
            margin={"r": 0, "t": 60, "l": 0, "b": 0}
        )

        st.plotly_chart(fig_map, use_container_width=True)

        st.caption(
            f"Mapped {len(matched_data)} of "
            f"{len(map_data)} state/region records. "
            "Hover over a region to inspect its metrics."
        )
# --------------------------------------------------
# 9. QUARTERLY TREND
# --------------------------------------------------

st.subheader("📈 Quarterly Transaction Trends")

if not filtered_txn.empty:
    quarterly_summary = (
        filtered_txn.groupby(["year", "quarter"], as_index=False)
        .agg(
            Transaction_Count=("trans_counts", "sum"),
            Transaction_Value=("amount", "sum")
        )
        .sort_values(["year", "quarter"])
    )

    quarterly_summary["Period"] = (
        quarterly_summary["year"].astype(str)
        + " Q"
        + quarterly_summary["quarter"].astype(str)
    )

    st.markdown("**Transaction Count Over Time**")

    st.line_chart(
        quarterly_summary,
        x="Period",
        y="Transaction_Count"
    )

    st.markdown("**Transaction Value Over Time**")

    st.line_chart(
        quarterly_summary,
        x="Period",
        y="Transaction_Value"
    )

# --------------------------------------------------
# 10. DEVICE BRAND ANALYSIS
# --------------------------------------------------

st.subheader("📱 Device Brand Analysis")

if not agg_user.empty:
    filtered_user = agg_user[
        agg_user["year"].isin(selected_years)
        & agg_user["quarter"].isin(selected_quarters)
        & agg_user["states"].isin(selected_states)
    ].copy()

    if not filtered_user.empty:
        brand_summary = (
            filtered_user.groupby("brand", as_index=False)
            .agg(User_Observations=("user_counts", "sum"))
            .sort_values("User_Observations", ascending=False)
        )

        st.bar_chart(
            brand_summary.head(10),
            x="brand",
            y="User_Observations"
        )

        st.caption(
            "Brand figures are aggregated observations across "
            "the selected periods, not unique users."
        )

# --------------------------------------------------
# 11. FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "PhonePe Pulse Analytics | Data period: 2018–2022"
)
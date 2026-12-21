import pandas as pd
import streamlit as st
import plotly.express as px

from database import connect_supabase_db

connection = connect_supabase_db()

cursor = connection.cursor()

# Function to read SQLQuery output, assign column names of database table to dataframe columns and rearrange index starts from 1

def read_sql(cursor):

    # code to get the column names from the SQL Query

    column_names = [desc[0] for desc in cursor.description]
    dict_columns = {}
    i = 0
    for column_name in column_names:

        # code to update column names in a Dictionary

        dict_columns.update({i:column_name})
        i+=1
    data_list = []

    for data in cursor:
        data_list.append(data)
    df = pd.DataFrame(data_list)

    # code to rename column names from the Dictionary

    df.rename(columns=dict_columns,inplace=True)

    # code to rearrange row index starts from 1

    df.index += 1
    return df

query = '''
            SELECT
                CAST("Date" AS DATE) AS "Date",
                "Time",
                "Booking_ID",
                "Booking_Status",
                "Customer_ID",
                "Vehicle_Type",
                "Pickup_Location",
                "Drop_Location",
                "Canceled_Rides_by_Customer",
                "Canceled_Rides_by_Driver",
                "Incomplete_Rides",
                "Incomplete_Rides_Reason",
                "Booking_Value",
                "Payment_Method",
                "Ride_Distance",
                "Driver_Ratings",
                "Customer_Rating"
            FROM "Ola_Ride_Booking"
        '''
              
cursor.execute(query)
df = read_sql(cursor)

# Convert Date column once
df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

# Remove time part (keep only date)
df["Date"] = df["Date"].dt.normalize()

# Sidebar filters
st.sidebar.header("Filters")

with st.sidebar.form("filter_form"):

    status = st.multiselect(
        "Booking Status",
        options=df["Booking_Status"].unique(),
        default=df["Booking_Status"].unique()
    )

    vehicle = st.multiselect(
        "Vehicle Type",
        options=df["Vehicle_Type"].unique(),
        default=df["Vehicle_Type"].unique()
    )

    payment = st.multiselect(
        "Payment Method",
        options=df["Payment_Method"].unique(),
        default=df["Payment_Method"].unique()
    )

    start_date = st.date_input(
        "Start Date",
        value=df["Date"].min().date()
    )

    end_date = st.date_input(
        "End Date",
        value=df["Date"].max().date()
    )

    # Ride Distance filter
    min_distance = float(df["Ride_Distance"].min())
    max_distance = float(df["Ride_Distance"].max())

    distance_range = st.slider(
        "Ride Distance (km)",
        min_value=min_distance,
        max_value=max_distance,
        value=(min_distance, max_distance)
    )

    # Booking Value filter
    min_value = float(df["Booking_Value"].min())
    max_value = float(df["Booking_Value"].max())

    booking_range = st.slider(
        "Booking Value (₹)",
        min_value=min_value,
        max_value=max_value,
        value=(min_value, max_value)
    )

    # Driver Rating filter
    driver_rating_range = st.slider(
        "Driver Rating",
        min_value=float(df["Driver_Ratings"].min()),
        max_value=float(df["Driver_Ratings"].max()),
        value=(
            float(df["Driver_Ratings"].min()),
            float(df["Driver_Ratings"].max())
        ),
        step=0.1
    )

    # Customer Rating filter
    customer_rating_range = st.slider(
        "Customer Rating",
        min_value=float(df["Customer_Rating"].min()),
        max_value=float(df["Customer_Rating"].max()),
        value=(
            float(df["Customer_Rating"].min()),
            float(df["Customer_Rating"].max())
        ),
        step=0.1
    )

    apply_filter = st.form_submit_button("🔍 Apply Filters")

# Convert Streamlit dates to pandas Timestamp
start_date = pd.Timestamp(start_date)
end_date = pd.Timestamp(end_date)


# Apply filter only after button click
filtered_df = df.copy()

if apply_filter:

    filtered_df = df[
        (df["Booking_Status"].isin(status)) &
        (df["Vehicle_Type"].isin(vehicle)) &
        (df["Payment_Method"].isin(payment)) &
        (df["Date"] >= start_date) &
        (df["Date"] <= end_date) &
        (df["Ride_Distance"].between(
            distance_range[0],
            distance_range[1]
        )) &
        (df["Booking_Value"].between(
            booking_range[0],
            booking_range[1]
        )) &
        (df["Driver_Ratings"].between(
            driver_rating_range[0],
            driver_rating_range[1]
        )) &
        (df["Customer_Rating"].between(
            customer_rating_range[0],
            customer_rating_range[1]
        ))
    ]

filtered_df = filtered_df.reset_index(drop=True)

filtered_df.index = filtered_df.index + 1

st.set_page_config(layout="wide")

st.markdown(
    """
    <div style="
        background-color: #F0F2F6;
        padding: 20px;
        border-radius: 12px;
        text-align: center;
        box-shadow: 2px 2px 8px rgba(0,0,0,0.10);
    ">
        <h1 style="
            color: black;
            font-size: 36px;
            font-weight: 800;
            margin: 0;
            letter-spacing: 1px;
        ">
            🚕 Ola Ride Insights Platform
        </h1>
    </div>
    """,
    unsafe_allow_html=True
)

st.markdown("<br><br>", unsafe_allow_html=True)

# Search by location

search = st.text_input("🔍 Search by location")

filtered_display = filtered_df.copy()

if search:
    filtered_display = filtered_display[
        filtered_display["Pickup_Location"].str.contains(search, case=False, na=False) |
        filtered_display["Drop_Location"].str.contains(search, case=False, na=False)
    ]

display_df = filtered_display.copy()

display_df["Date"] = display_df["Date"].dt.strftime("%Y-%m-%d")

display_df = display_df[
    [
        "Date",
        "Time",
        "Booking_ID",
        "Booking_Status",
        "Customer_ID",
        "Vehicle_Type",
        "Pickup_Location",
        "Drop_Location",
        "Canceled_Rides_by_Customer",
        "Canceled_Rides_by_Driver",
        "Incomplete_Rides_Reason",
        "Booking_Value",
        "Payment_Method",
        "Ride_Distance",
        "Driver_Ratings",
        "Customer_Rating"
    ]
].rename(columns={
    "Booking_ID": "Booking ID",
    "Customer_ID": "Customer ID",
    "Booking_Status": "Status",
    "Vehicle_Type": "Vehicle Type",
    "Pickup_Location": "Pickup From",
    "Drop_Location": "Drop To",
    "Canceled_Rides_by_Customer": "Customer Cancel Reason",
    "Canceled_Rides_by_Driver": "Driver Cancel Reason",
    "Incomplete_Rides_Reason": "Incomplete Reason",
    "Booking_Value": "Fare (₹)",
    "Payment_Method": "Payment Mode",
    "Ride_Distance": "Distance (km)",
    "Driver_Ratings": "Driver Rating",
    "Customer_Rating": "customer Rating"
})

st.dataframe(display_df, use_container_width=True)

st.markdown("<br>", unsafe_allow_html=True)

# KPI Cards

cancelled_status = [
    "Canceled by Driver",
    "Canceled by Customer",
    "Driver Not Found"
]

total_bookings = len(filtered_df)

booking_value = filtered_df["Booking_Value"].sum()

avg_distance = filtered_df["Ride_Distance"].mean()

cancel = (
    filtered_df["Booking_Status"]
    .isin(cancelled_status)
    .mean() * 100
    if not filtered_df.empty else 0
)

col1, col2, col3, col4 = st.columns(4)

def metric_card(col, title, value, icon):
    with col:
        st.markdown(
            f"""
            <div style="
                background-color: #F0F2F6;
                padding: 20px;
                border-radius: 12px;
                text-align: center;
                box-shadow: 2px 2px 8px rgba(0,0,0,0.10);
                border-left: 5px solid #FF8C00;
            ">
                <div style="font-size:28px;">{icon}</div>
                <div style="
                    color:#555;
                    font-size:15px;
                    font-weight:600;
                ">{title}</div>
                <div style="
                    color:#222;
                    font-size:26px;
                    font-weight:bold;
                    margin-top:8px;
                ">{value}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

metric_card(col1, "Total Bookings", f"{total_bookings:,}", "🚕")
metric_card(col2, "Booking Value", f"₹{booking_value:,.0f}", "💰")
metric_card(col3, "Average Distance", f"{avg_distance:.2f} km" if not filtered_df.empty else "0.00 km", "📍")
metric_card(col4, "Cancellation Rate", f"{cancel:.1f}%", "❌")

st.markdown("<br>", unsafe_allow_html=True)

# Interactive Charts

# Booking trends

trend = filtered_df.groupby("Date").size()

st.subheader("📈 Daily Ride Booking Trend")

st.line_chart(trend)

st.markdown("<br>", unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:

    # Vehicle Distribution

    vehicle = filtered_df["Vehicle_Type"].value_counts()

    st.subheader("🚗 Bookings by Vehicle Type")

    st.bar_chart(vehicle)

with col2:

    # Revenue Trend

    rev = filtered_df.groupby("Date")["Booking_Value"].sum()

    st.subheader("💰 Daily Revenue Trend")

    st.area_chart(rev)

st.markdown("<br>", unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:

    # Rating Distribution

    fig = px.histogram(
        filtered_df,
        x="Driver_Ratings",
        nbins=10
    )

    st.subheader("⭐ Driver Rating Distribution")

    st.plotly_chart(fig, use_container_width=True)

with col2:

    fig = px.histogram(
        filtered_df,
        x="Customer_Rating",
        nbins=10
    )

    st.subheader("⭐ Customer Rating Distribution")

    st.plotly_chart(fig, use_container_width=True)
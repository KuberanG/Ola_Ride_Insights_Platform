import pandas as pd
import streamlit as st

st.set_page_config(layout="wide")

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

# code to create sidebar with radio buttons 

with st.sidebar:
    add_radio = st.radio(
        "",
        ("Explore", "Tableau Dashboard", "SQL Queries")
    )

def header():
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


if add_radio == 'Explore':

    st.set_page_config(layout="wide")

    header()

    st.markdown("<br>", unsafe_allow_html=True)

    # Use your file path here

    img_home_path = r'/home/rajesh-vijayakumar/Desktop/GUVI_AIML/Ola_Ride_Insights/data/raw/input_images/ola.webp' 
    st.image(img_home_path,use_container_width=True)

    st.markdown(
        """
        <style>
        div.stButton > button {
            background: linear-gradient(90deg, #FF6B00, #FF9E45);
            color: white;
            font-size: 18px;
            font-weight: bold;
            border: none;
            border-radius: 10px;
            padding: 12px 20px;
            transition: all 0.3s ease;
        }

        div.stButton > button:hover {
            background: linear-gradient(90deg, #E65C00, #FF7A1A);
            color: white;
            border: none;
            transform: scale(1.02);
            box-shadow: 0 4px 12px rgba(255, 107, 0, 0.3);
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    if st.button("🚕 Explore Ride Insights", use_container_width=True):
        st.switch_page("pages/Ola_Ride_Filter.py")

elif add_radio == 'Tableau Dashboard':

    st.set_page_config(layout="wide")

    header()

    st.markdown("<br>", unsafe_allow_html=True)

    tableau_url = (
    "https://public.tableau.com/views/Ola_Booking/Dashboard2"
    "?:showVizHome=no"
    )

    st.components.v1.iframe(
        tableau_url,
        width=1280,
        height=720
    )

elif add_radio == 'SQL Queries':

    st.set_page_config(layout="wide")

    header()

    options = (
                '--Select a Query--',
                'Show all successful bookings',
                'Average ride distance for each vehicle type',
                'Number of rides cancelled by customers',
                'Top 5 customers who booked the highest number of rides',
                'Number of rides cancelled by drivers due to personal and car-related issues',
                'Maximum and minimum driver ratings for Prime Sedan bookings',
                'Show all Rides where payment was made using UPI',
                'Average customer rating per vehicle type',
                'Total booking value of rides completed successfully',
                'Show all incomplete rides along with the reason'
              )

    option = st.selectbox('', options)

    if option == options[0]:

        img_select_path = r'/home/rajesh-vijayakumar/Desktop/GUVI_AIML/Ola_Ride_Insights/data/raw/input_images/select_option.png' 
        st.image(img_select_path,use_container_width=True)

    elif option == options[1]:

        st.header('All successful bookings')

        # 1. Query to find all successful bookings.

        query = '''
                    SELECT
                        CAST("Date" AS DATE) AS "Date",
                        "Booking_ID",
                        "Booking_Status",
                        "Customer_ID",
                        "Vehicle_Type",
                        "Pickup_Location",
                        "Drop_Location",
                        "V_TAT",
                        "C_TAT",
                        "Booking_Value",
                        "Payment_Method",
                        "Ride_Distance",
                        "Driver_Ratings",
                        "Customer_Rating"
                    FROM "Ola_Ride_Booking"
                    WHERE "Booking_Status" = 'Success'
                    ORDER BY "Date"
                '''
              
        cursor.execute(query)
        df = read_sql(cursor)
        st.dataframe(df)

        st.write('')
        st.write('')


        st.subheader("Insight")

        st.markdown("""
                        Successful rides were distributed across various vehicle types, with customers using multiple payment methods.
                        Both driver and customer ratings remained consistently high, indicating satisfactory service quality for completed bookings.
                    """)
        
    elif option == options[2]:

        st.header('Average ride distance for each vehicle type')

        # 2. Query to find average ride distance for each vehicle type.

        query = '''
                    SELECT "Vehicle_Type", ROUND(AVG("Ride_Distance"),2) AS "Average_Ride_Distance"
                    FROM "Ola_Ride_Booking"
                    WHERE "Booking_Status" = 'Success' 
                        AND "Incomplete_Rides" = 'No'
                    GROUP BY "Vehicle_Type"
                    ORDER BY "Average_Ride_Distance" DESC
                '''
               
        cursor.execute(query)
        df = read_sql(cursor)
        st.dataframe(
                        df,
                        column_config={
                            "Average_Ride_Distance": st.column_config.NumberColumn(
                                "Average_Ride_Distance",
                                format="%.2f"
                            )
                        }
                    )

        st.write('')
        st.write('')


        st.subheader("Insight")

        st.markdown("""
                        Average ride distances are nearly identical (~25 km) across all vehicle types except Auto, 
                        which serves substantially shorter trips with an average distance of 10.06 km.
                    """)
        
    elif option == options[3]:

        st.header('Number of rides cancelled by customers')

        # 3. Query to find the number of rides cancelled by customers.

        query = '''
                    SELECT COUNT(*) AS "Total_Customer_Cancellations"
                    FROM "Ola_Ride_Booking"
                    WHERE "Booking_Status" = 'Canceled by Customer'
                '''
        
        cursor.execute(query)
        df = read_sql(cursor)
        st.dataframe(df)

        st.write('')
        st.write('')


        st.subheader("Insight")

        st.markdown("""
                        Customers cancelled 10,499 rides, highlighting the need to investigate cancellation patterns and improve the booking experience.
                    """)
        
    elif option == options[4]:

        st.header('Top 5 customers who booked the highest number of rides')

        # 4. Query to find top 5 customers who booked the highest number of rides.

        query = '''
                    SELECT "Customer_ID", COUNT(*) AS "Total_Rides"
                    FROM "Ola_Ride_Booking"
                    GROUP BY "Customer_ID"
                    ORDER BY "Total_Rides" DESC
                    LIMIT 5
                '''
        
        cursor.execute(query)
        df = read_sql(cursor)
        st.table(df)

        st.write('')
        st.write('')


        st.subheader("Insight")

        st.markdown("""
                        The most active customer completed 5 bookings, while the remaining top customers each made 4 bookings, 
                        indicating a balanced distribution of ride activity among frequent users.
                    """)
        
    elif option == options[5]:

        st.header('Number of rides cancelled by drivers due to personal and car-related issues')

        # 5. Query to find the Number of rides cancelled by drivers due to personal and car-related issues.

        query = '''
                    SELECT COUNT(*) AS "Total_Driver_Cancellations"
                    FROM "Ola_Ride_Booking"
                    WHERE "Booking_Status" = 'Canceled by Driver'
                        AND "Canceled_Rides_by_Driver" = 'Personal & Car related issue'
                '''
        
        cursor.execute(query)
        df = read_sql(cursor)
        st.dataframe(df)

        st.write('')
        st.write('')


        st.subheader("Insight")

        st.markdown("""
                        Drivers cancelled 6,542 rides because of personal or vehicle-related issues, 
                        highlighting a key operational factor impacting ride completion rates.
                    """)
        
    elif option == options[6]:

        st.header('Maximum and Minimum driver ratings for Prime Sedan bookings')

        # 6. Query to find maximum and minimum driver ratings for Prime Sedan bookings.

        query = '''
                    SELECT
                        MAX("Driver_Ratings") AS "Max_Driver_Rating",
                        MIN("Driver_Ratings") AS "Min_Driver_Rating"
                    FROM "Ola_Ride_Booking"
                    WHERE "Booking_Status" = 'Success'
                        AND "Vehicle_Type" = 'Prime Sedan'
                        AND "Incomplete_Rides" = 'No'
                '''
                
        cursor.execute(query)
        df = read_sql(cursor)
        st.dataframe(df)

        st.write('')
        st.write('')


        st.subheader("Insight")

        st.markdown("""
                        Driver ratings for Prime Sedan bookings ranged from 3 to 5, 
                        reflecting consistently good service quality with several top-rated ride experiences.
                    """)
        
    elif option == options[7]:

        st.header('All Rides where payment was made using UPI')

        # 7. Query to find all Rides where payment was made using UPI.

        query = '''
                    SELECT
                        CAST("Date" AS DATE) AS "Date",
                        "Booking_ID",
                        "Customer_ID",
                        "Vehicle_Type",
                        "Pickup_Location",
                        "Drop_Location",
                        "V_TAT",
                        "C_TAT",
                        "Booking_Value",
                        "Payment_Method",
                        "Ride_Distance",
                        "Driver_Ratings",
                        "Customer_Rating"
                    FROM "Ola_Ride_Booking"
                    WHERE "Payment_Method" = 'UPI'
                    ORDER BY "Date"
                '''
        
        cursor.execute(query)
        df = read_sql(cursor)
        st.dataframe(df)

        st.write('')
        st.write('')

            
        st.subheader("Insight")

        st.markdown("""
                        UPI is a preferred payment option across multiple vehicle types and ride distances, 
                        highlighting strong customer adoption of digital payments.
                    """)
        
    elif option == options[8]:
                
        st.header('Average customer rating per vehicle type')

        # 8. Query to find the average customer rating per vehicle type.

        query = '''
                    SELECT
                        "Vehicle_Type",
                        ROUND(AVG("Customer_Rating")::numeric, 2) AS "Average_Customer_Rating"
                    FROM "Ola_Ride_Booking"
                    WHERE "Booking_Status" = 'Success'
                        AND "Incomplete_Rides" = 'No'
                    GROUP BY "Vehicle_Type"
                    ORDER BY "Average_Customer_Rating" DESC
                '''
        
        cursor.execute(query)
        df = read_sql(cursor)
        st.dataframe(
                        df,
                        column_config={
                            "Average_Customer_Rating": st.column_config.NumberColumn(
                                "Average_Customer_Rating",
                                format="%.2f"
                            )
                        }
                    )
        st.write('')
        st.write('')


        st.subheader("Insight")

        st.markdown("""
                        Average customer ratings remain consistently high (~4.0) across all vehicle types, indicating strong overall customer satisfaction.
                    """)
        
    elif option == options[9]:

        st.header('Total booking value of successfully completed rides')

        # 9. Query to find total booking value of successfully completed rides.

        query = '''
                    SELECT
                        SUM("Booking_Value") AS "Total_Booking_Value"
                    FROM "Ola_Ride_Booking"
                    WHERE "Booking_Status" = 'Success'
                        AND "Incomplete_Rides" = 'No'
                '''
        
        cursor.execute(query)
        df = read_sql(cursor)
        st.dataframe(df)

        st.write('')
        st.write('')


        st.subheader("Insight")

        st.markdown("""
                        Completed rides contributed a total booking value of ₹3.28 crore, demonstrating strong revenue generation from successful bookings.
                    """)
        
    elif option == options[10]:

        st.header('All incomplete rides along with the reason')

        # 10. Query to find all incomplete rides along with the reason.

        query = '''
                    SELECT
                        CAST("Date" AS DATE) AS "Date",
                        "Booking_ID",                
                        "Customer_ID",
                        "Vehicle_Type",
                        "Pickup_Location",
                        "Drop_Location",
                        "Incomplete_Rides_Reason",
                        "Booking_Value",
                        "Payment_Method",
                        "Ride_Distance"
                    FROM "Ola_Ride_Booking"
                    WHERE "Booking_Status" = 'Success'
                        AND "Incomplete_Rides" = 'Yes'
                    ORDER BY "Date"
                '''
        
        cursor.execute(query)
        df = read_sql(cursor)
        st.dataframe(df)

        st.write('')
        st.write('')


        st.subheader("Insight")

        st.markdown("""
                        Incomplete rides were mainly caused by customer demand issues, vehicle breakdowns and other operational factors, 
                        leading to missed revenue opportunities and reduced ride completion rates.
                    """)
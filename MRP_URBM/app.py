import streamlit as st
from datetime import date, timedelta
from mrp_logic import generate_weekly_mrp, export_weekly_mrp_to_excel, get_purchase_orders
import pandas as pd
import plotly.express as px
import plotly.figure_factory as ff


st.set_page_config(page_title="Weekly Order-Based MRP Dashboard", layout="wide")
st.title("Weekly MRP Dashboard for Belt Production")


# Weekly selection
col1, col2 = st.columns(2)
with col1:
    start_week = st.date_input("Week Start Date (Monday)", value=date.today())
with col2:
    end_week = st.date_input("Week End Date (Sunday)", value=date.today()+timedelta(days=6))


if start_week > end_week:
    st.error("Start week must be before end week.")


if st.button("Generate Weekly MRP"):
    with st.spinner("Calculating weekly MRP..."):
        detail_df, agg_df = generate_weekly_mrp(start_week, end_week)


    if detail_df.empty:
        st.info("No orders found for this week.")
    else:
        st.subheader("Weekly Detailed MRP")
        st.dataframe(detail_df)


        st.subheader("Aggregated Material Shortages")
        st.dataframe(agg_df)


        # Bar chart per belt
        st.subheader("Planned Production per Belt")
        belt_summary = detail_df.groupby(['belt_name']).agg({'required_qty':'sum'}).reset_index()
        fig_bar = px.bar(belt_summary, x='belt_name', y='required_qty', text='required_qty')
        st.plotly_chart(fig_bar, use_container_width=True)


        # Drill-down per belt
        st.subheader("Drill-Down Material Details")
        selected_belt = st.selectbox('Select Belt', options=detail_df['belt_name'].unique())
        belt_df = detail_df[detail_df['belt_name']==selected_belt]
        st.dataframe(belt_df)


        # Gantt chart   
        st.subheader(f"Gantt Chart for {selected_belt}")
        gantt_data = []
        for idx, row in belt_df.iterrows():
            gantt_data.append(dict(Task=row['material_name'], Start=start_week, Finish=end_week, Resource='Consumption'))
            if row['incoming_qty'] > 0:
                gantt_data.append(dict(Task=row['material_name'], Start=start_week, Finish=end_week, Resource='Incoming PO'))
        colors = {'Consumption':'rgb(255,0,0)','Incoming PO':'rgb(0,255,0)'}
        fig_gantt = ff.create_gantt(gantt_data, index_col='Resource', show_colorbar=True, group_tasks=True, colors=colors)
        st.plotly_chart(fig_gantt, use_container_width=True)


        # Export
        st.markdown("### Export Reports")
        excel_file = export_weekly_mrp_to_excel(detail_df, agg_df, filename='weekly_mrp.xlsx')
        with open(excel_file, 'rb') as f:
            st.download_button('Download MRP Excel', data=f, file_name='weekly_mrp.xlsx')
        st.download_button('Download Detailed CSV', data=detail_df.to_csv(index=False).encode('utf-8'), file_name='weekly_mrp_detail.csv')
        st.download_button('Download Aggregated CSV', data=agg_df.to_csv(index=False).encode('utf-8'), file_name='weekly_mrp_aggregated.csv')
#Purchase Orders
st.markdown("---")
st.subheader("Purchase Orders")
po_df = get_purchase_orders()
if po_df is None or po_df.empty:
    st.info("No Purchase Order Found")        
else:
    st.dataframe(po_df)

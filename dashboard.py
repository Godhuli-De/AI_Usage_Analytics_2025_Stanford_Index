import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
import os
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="AI Usage Analytics Dashboard",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        color: #1f77b4;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .category-header {
        font-size: 1.5rem;
        font-weight: bold;
        color: #2c3e50;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_processed_data():
    """Load all processed data files."""
    data = {}
    processed_dir = "processed_data"
    
    if not os.path.exists(processed_dir):
        st.error("Processed data directory not found. Please run data_processor.py first.")
        return None, None
    
    # Load metadata
    with open(os.path.join(processed_dir, "metadata.json"), 'r') as f:
        metadata = json.load(f)
    
    # Load summary
    with open(os.path.join(processed_dir, "summary.json"), 'r') as f:
        summary = json.load(f)
    
    # Load data files
    for category in metadata.keys():
        safe_filename = category.replace(" ", "_").replace(".", "").replace("/", "_")
        file_path = os.path.join(processed_dir, f"{safe_filename}.csv")
        if os.path.exists(file_path):
            data[category] = pd.read_csv(file_path)
    
    return data, metadata, summary

def create_overview_metrics(summary):
    """Create overview metrics display."""
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="📊 Total Categories",
            value=summary['total_categories']
        )
    
    with col2:
        st.metric(
            label="📁 Total Files",
            value=summary['total_files_processed']
        )
    
    with col3:
        st.metric(
            label="📈 Total Data Points",
            value=f"{summary['total_rows']:,}"
        )
    
    with col4:
        # Calculate unique countries across all categories
        all_countries = set()
        for cat_data in summary['categories'].values():
            all_countries.update(cat_data.get('countries', []))
        st.metric(
            label="🌍 Countries Covered",
            value=len(all_countries)
        )

def create_country_analysis(data):
    """Create country-wise analysis visualizations."""
    st.markdown('<div class="category-header">🌍 Global AI Adoption Analysis</div>', unsafe_allow_html=True)
    
    # Focus on Public Opinion and Economy data for country analysis
    public_opinion = data.get('8. Public Opinion')
    economy = data.get('4. Economy')
    
    if public_opinion is not None and not public_opinion.empty:
        # Filter for latest year data - handle mixed data types
        numeric_years = pd.to_numeric(public_opinion['Year'], errors='coerce')
        latest_year = numeric_years.max()
        latest_data = public_opinion[pd.to_numeric(public_opinion['Year'], errors='coerce') == latest_year]
        
        if 'Country' in latest_data.columns and 'Percentage' in latest_data.columns:
            # Group by country and get average percentage
            country_sentiment = latest_data.groupby('Country')['Percentage'].mean().reset_index()
            country_sentiment = country_sentiment.sort_values('Percentage', ascending=False).head(20)
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Top 20 Countries - AI Sentiment (2024)")
                fig = px.bar(
                    country_sentiment,
                    x='Percentage',
                    y='Country',
                    orientation='h',
                    color='Percentage',
                    color_continuous_scale='viridis',
                    title="Average AI Sentiment by Country"
                )
                fig.update_layout(height=600)
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # World map visualization
                st.subheader("Global AI Sentiment Map")
                fig = px.choropleth(
                    country_sentiment,
                    locations='Country',
                    color='Percentage',
                    locationmode='country names',
                    color_continuous_scale='viridis',
                    title="AI Sentiment Worldwide"
                )
                fig.update_layout(height=600)
                st.plotly_chart(fig, use_container_width=True)
    
    # AI Job Postings Analysis
    if economy is not None and not economy.empty:
        if 'AI_Job_Percentage' in economy.columns and 'Country' in economy.columns:
            # Get latest year data for job postings
            latest_job_data = economy[economy['Year'] == economy['Year'].max()]
            job_by_country = latest_job_data.groupby('Country')['AI_Job_Percentage'].mean().reset_index()
            job_by_country = job_by_country.sort_values('AI_Job_Percentage', ascending=False).head(15)
            
            st.subheader("AI Job Postings by Country (Latest Year)")
            fig = px.bar(
                job_by_country,
                x='Country',
                y='AI_Job_Percentage',
                color='AI_Job_Percentage',
                color_continuous_scale='blues',
                title="AI Job Postings as % of Total Job Postings"
            )
            fig.update_xaxes(tickangle=45)
            fig.update_layout(height=500)
            st.plotly_chart(fig, use_container_width=True)

def create_time_series_analysis(data):
    """Create time series analysis."""
    st.markdown('<div class="category-header">📈 Temporal Trends Analysis</div>', unsafe_allow_html=True)
    
    # Public Opinion Trends
    public_opinion = data.get('8. Public Opinion')
    if public_opinion is not None and not public_opinion.empty:
        if 'Year' in public_opinion.columns and 'Percentage' in public_opinion.columns:
            # Global trend over time
            yearly_sentiment = public_opinion.groupby('Year')['Percentage'].mean().reset_index()
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Global AI Sentiment Trend")
                fig = px.line(
                    yearly_sentiment,
                    x='Year',
                    y='Percentage',
                    title="Average AI Sentiment Over Time",
                    markers=True
                )
                fig.update_layout(height=400)
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # Top countries trend
                top_countries = ['United States', 'China', 'Germany', 'United Kingdom', 'Japan']
                country_trends = public_opinion[public_opinion['Country'].isin(top_countries)]
                
                if not country_trends.empty:
                    country_yearly = country_trends.groupby(['Year', 'Country'])['Percentage'].mean().reset_index()
                    
                    st.subheader("AI Sentiment Trends - Major Countries")
                    fig = px.line(
                        country_yearly,
                        x='Year',
                        y='Percentage',
                        color='Country',
                        title="AI Sentiment by Country Over Time",
                        markers=True
                    )
                    fig.update_layout(height=400)
                    st.plotly_chart(fig, use_container_width=True)
    
    # Economy trends
    economy = data.get('4. Economy')
    if economy is not None and not economy.empty:
        if 'AI_Job_Percentage' in economy.columns and 'Year' in economy.columns:
            # AI job posting trends
            job_trends = economy.groupby('Year')['AI_Job_Percentage'].mean().reset_index()
            
            st.subheader("Global AI Job Posting Trends")
            fig = px.line(
                job_trends,
                x='Year',
                y='AI_Job_Percentage',
                title="AI Job Postings as % of Total Jobs Over Time",
                markers=True
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)

def create_category_breakdown(data, metadata):
    """Create category-wise breakdown."""
    st.markdown('<div class="category-header">📊 Data Category Analysis</div>', unsafe_allow_html=True)
    
    # Category overview
    category_stats = []
    for category, meta in metadata.items():
        category_stats.append({
            'Category': category,
            'Files': meta['file_count'],
            'Data Points': meta['total_rows'],
            'Countries': len(meta['countries']),
            'Year Range': f"{min(meta['years']) if meta['years'] else 'N/A'}-{max(meta['years']) if meta['years'] else 'N/A'}"
        })
    
    category_df = pd.DataFrame(category_stats)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Data Points by Category")
        fig = px.pie(
            category_df,
            values='Data Points',
            names='Category',
            title="Distribution of Data Points Across Categories"
        )
        fig.update_layout(height=500)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Category Statistics")
        st.dataframe(category_df, use_container_width=True)

def create_interactive_filters(data):
    """Create interactive filtering section."""
    st.markdown('<div class="category-header">🔍 Interactive Data Explorer</div>', unsafe_allow_html=True)
    
    # Category selection
    selected_category = st.selectbox(
        "Select a category to explore:",
        options=list(data.keys()),
        index=7  # Default to Public Opinion
    )
    
    if selected_category and selected_category in data:
        df = data[selected_category]
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Country filter
            if 'Country' in df.columns:
                countries = ['All'] + sorted(df['Country'].dropna().unique().tolist())
                selected_countries = st.multiselect(
                    "Select Countries:",
                    options=countries,
                    default=['All']
                )
        
        with col2:
            # Year filter
            if 'Year' in df.columns:
                years = sorted(df['Year'].dropna().unique().tolist())
                if years:
                    year_range = st.slider(
                        "Select Year Range:",
                        min_value=int(min(years)),
                        max_value=int(max(years)),
                        value=(int(min(years)), int(max(years)))
                    )
        
        # Apply filters
        filtered_df = df.copy()
        
        if 'Country' in df.columns and 'All' not in selected_countries:
            filtered_df = filtered_df[filtered_df['Country'].isin(selected_countries)]
        
        if 'Year' in df.columns and 'year_range' in locals():
            filtered_df = filtered_df[
                (filtered_df['Year'] >= year_range[0]) & 
                (filtered_df['Year'] <= year_range[1])
            ]
        
        # Display filtered data
        st.subheader(f"Filtered Data: {selected_category}")
        st.write(f"Showing {len(filtered_df)} rows out of {len(df)} total rows")
        
        # Show sample data
        if not filtered_df.empty:
            st.dataframe(filtered_df.head(100), use_container_width=True)
            
            # Download button
            csv = filtered_df.to_csv(index=False)
            st.download_button(
                label="Download filtered data as CSV",
                data=csv,
                file_name=f"{selected_category.replace(' ', '_')}_filtered.csv",
                mime="text/csv"
            )

def main():
    """Main dashboard function."""
    # Header
    st.markdown('<div class="main-header">🤖 AI Usage Analytics Dashboard</div>', unsafe_allow_html=True)
    st.markdown("### Stanford AI Index Report 2025 - Interactive Analysis")
    
    # Load data
    with st.spinner("Loading processed data..."):
        result = load_processed_data()
        if result is None:
            st.stop()
        data, metadata, summary = result
    
    # Sidebar
    st.sidebar.title("Navigation")
    page = st.sidebar.radio(
        "Select Analysis:",
        ["Overview", "Global Analysis", "Time Trends", "Category Breakdown", "Data Explorer"]
    )
    
    # Main content based on selection
    if page == "Overview":
        st.markdown("## 📊 Dashboard Overview")
        create_overview_metrics(summary)
        
        st.markdown("## 📋 Data Summary")
        st.write("This dashboard analyzes AI usage patterns across different dimensions using the Stanford AI Index Report 2025 dataset.")
        
        # Key insights
        st.markdown("### 🔍 Key Insights Available:")
        st.markdown("""
        - **Global Coverage**: Data from 300+ countries and regions
        - **Temporal Analysis**: Trends from 1995 to 2025
        - **Multi-dimensional**: 8 major categories including Economy, Public Opinion, Research & Development
        - **Rich Dataset**: 53,000+ data points from 305 source files
        """)
        
    elif page == "Global Analysis":
        create_country_analysis(data)
        
    elif page == "Time Trends":
        create_time_series_analysis(data)
        
    elif page == "Category Breakdown":
        create_category_breakdown(data, metadata)
        
    elif page == "Data Explorer":
        create_interactive_filters(data)
    
    # Footer
    st.markdown("---")
    st.markdown("**Data Source**: Stanford AI Index Report 2025 | **Dashboard Created**: " + datetime.now().strftime("%Y-%m-%d"))

if __name__ == "__main__":
    main()

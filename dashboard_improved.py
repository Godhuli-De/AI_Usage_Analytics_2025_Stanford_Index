import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
import os
import numpy as np
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Page configuration
st.set_page_config(
    page_title="AI Usage Analytics Dashboard",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Enhanced Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3.5rem;
        font-weight: bold;
        text-align: center;
        background: linear-gradient(90deg, #1f77b4, #ff7f0e, #2ca02c);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 2rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 15px;
        box-shadow: 0 8px 32px rgba(0,0,0,0.1);
        margin: 0.5rem 0;
        text-align: center;
    }
    .category-header {
        font-size: 2rem;
        font-weight: bold;
        color: #2c3e50;
        margin: 2rem 0 1rem 0;
        padding: 1rem;
        background: linear-gradient(90deg, #f8f9fa, #e9ecef);
        border-left: 5px solid #1f77b4;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .insight-box {
        background: linear-gradient(135deg, #74b9ff, #0984e3);
        color: white;
        padding: 1.5rem;
        border-radius: 15px;
        margin: 1rem 0;
        box-shadow: 0 8px 32px rgba(0,0,0,0.1);
    }
    .error-box {
        background: linear-gradient(135deg, #fd79a8, #e84393);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
    .success-box {
        background: linear-gradient(135deg, #00b894, #00a085);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
    .stSelectbox > div > div {
        background-color: #f8f9fa;
        border-radius: 10px;
    }
    .stMultiSelect > div > div {
        background-color: #f8f9fa;
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_processed_data():
    """Load all processed data files with enhanced error handling."""
    data = {}
    processed_dir = "processed_data"
    
    if not os.path.exists(processed_dir):
        st.error("🚨 Processed data directory not found. Please run data_processor.py first.")
        return None, None, None
    
    try:
        # Load metadata
        with open(os.path.join(processed_dir, "metadata.json"), 'r') as f:
            metadata = json.load(f)
        
        # Load summary
        with open(os.path.join(processed_dir, "summary.json"), 'r') as f:
            summary = json.load(f)
        
        # Load data files with enhanced data type handling
        for category in metadata.keys():
            safe_filename = category.replace(" ", "_").replace(".", "").replace("/", "_")
            file_path = os.path.join(processed_dir, f"{safe_filename}.csv")
            if os.path.exists(file_path):
                df = pd.read_csv(file_path, low_memory=False)
                
                # Enhanced data cleaning
                if 'Year' in df.columns:
                    df['Year'] = pd.to_numeric(df['Year'], errors='coerce')
                
                if 'Percentage' in df.columns:
                    df['Percentage'] = pd.to_numeric(df['Percentage'], errors='coerce')
                
                if 'AI_Job_Percentage' in df.columns:
                    df['AI_Job_Percentage'] = pd.to_numeric(df['AI_Job_Percentage'], errors='coerce')
                
                # Clean country names
                if 'Country' in df.columns:
                    df['Country'] = df['Country'].astype(str).str.strip()
                    df = df[df['Country'] != 'nan']
                
                data[category] = df
        
        return data, metadata, summary
        
    except Exception as e:
        st.error(f"🚨 Error loading data: {str(e)}")
        return None, None, None

def create_enhanced_metrics(summary):
    """Create enhanced overview metrics with better styling."""
    st.markdown('<div class="category-header">📊 Dashboard Overview</div>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <h2>📊</h2>
            <h3>{summary['total_categories']}</h3>
            <p>Total Categories</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <h2>📁</h2>
            <h3>{summary['total_files_processed']}</h3>
            <p>Total Files</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <h2>📈</h2>
            <h3>{summary['total_rows']:,}</h3>
            <p>Data Points</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        # Calculate unique countries
        all_countries = set()
        for cat_data in summary['categories'].values():
            countries = cat_data.get('countries', [])
            # Filter out NaN and None values
            valid_countries = [c for c in countries if c and str(c) != 'nan' and str(c) != 'None']
            all_countries.update(valid_countries)
        
        st.markdown(f"""
        <div class="metric-card">
            <h2>🌍</h2>
            <h3>{len(all_countries)}</h3>
            <p>Countries</p>
        </div>
        """, unsafe_allow_html=True)

def create_enhanced_country_analysis(data):
    """Create enhanced country-wise analysis with better error handling."""
    st.markdown('<div class="category-header">🌍 Global AI Adoption Analysis</div>', unsafe_allow_html=True)
    
    public_opinion = data.get('8. Public Opinion')
    economy = data.get('4. Economy')
    
    # Public Opinion Analysis
    if public_opinion is not None and not public_opinion.empty:
        try:
            # Clean and filter data
            clean_data = public_opinion.dropna(subset=['Year', 'Country', 'Percentage'])
            clean_data = clean_data[clean_data['Country'] != 'nan']
            
            if not clean_data.empty:
                latest_year = clean_data['Year'].max()
                latest_data = clean_data[clean_data['Year'] == latest_year]
                
                if not latest_data.empty:
                    # Country sentiment analysis
                    country_sentiment = latest_data.groupby('Country')['Percentage'].mean().reset_index()
                    country_sentiment = country_sentiment.sort_values('Percentage', ascending=False).head(20)
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.subheader(f"🏆 Top 20 Countries - AI Sentiment ({int(latest_year)})")
                        
                        fig = px.bar(
                            country_sentiment,
                            x='Percentage',
                            y='Country',
                            orientation='h',
                            color='Percentage',
                            color_continuous_scale='RdYlBu_r',
                            title=f"Average AI Sentiment by Country ({int(latest_year)})",
                            labels={'Percentage': 'AI Sentiment (%)', 'Country': 'Country'}
                        )
                        
                        fig.update_layout(
                            height=600,
                            font=dict(size=12),
                            title_font_size=16,
                            showlegend=False,
                            plot_bgcolor='rgba(0,0,0,0)',
                            paper_bgcolor='rgba(0,0,0,0)',
                            margin=dict(l=0, r=0, t=50, b=0)
                        )
                        
                        fig.update_traces(
                            texttemplate='%{x:.1f}%',
                            textposition='outside',
                            hovertemplate='<b>%{y}</b><br>Sentiment: %{x:.1f}%<extra></extra>'
                        )
                        
                        st.plotly_chart(fig, use_container_width=True)
                    
                    with col2:
                        st.subheader("🗺️ Global AI Sentiment Map")
                        
                        fig = px.choropleth(
                            country_sentiment,
                            locations='Country',
                            color='Percentage',
                            locationmode='country names',
                            color_continuous_scale='RdYlBu_r',
                            title="AI Sentiment Worldwide",
                            labels={'Percentage': 'AI Sentiment (%)'}
                        )
                        
                        fig.update_layout(
                            height=600,
                            geo=dict(
                                showframe=False,
                                showcoastlines=True,
                                projection_type='equirectangular'
                            ),
                            title_font_size=16,
                            plot_bgcolor='rgba(0,0,0,0)',
                            paper_bgcolor='rgba(0,0,0,0)'
                        )
                        
                        st.plotly_chart(fig, use_container_width=True)
                    
                    # Insights box
                    top_country = country_sentiment.iloc[0]
                    st.markdown(f"""
                    <div class="insight-box">
                        <h4>🔍 Key Insights</h4>
                        <p>• <strong>{top_country['Country']}</strong> leads with {top_country['Percentage']:.1f}% AI sentiment</p>
                        <p>• Data covers {len(country_sentiment)} countries in {int(latest_year)}</p>
                        <p>• Average global sentiment: {country_sentiment['Percentage'].mean():.1f}%</p>
                    </div>
                    """, unsafe_allow_html=True)
                
        except Exception as e:
            st.markdown(f"""
            <div class="error-box">
                <h4>⚠️ Public Opinion Data Issue</h4>
                <p>Unable to process public opinion data: {str(e)}</p>
            </div>
            """, unsafe_allow_html=True)
    
    # Economy Analysis
    if economy is not None and not economy.empty:
        try:
            # Clean economy data
            econ_clean = economy.dropna(subset=['Year', 'Country', 'AI_Job_Percentage'])
            econ_clean = econ_clean[econ_clean['Country'] != 'nan']
            
            if not econ_clean.empty:
                latest_year_econ = econ_clean['Year'].max()
                latest_job_data = econ_clean[econ_clean['Year'] == latest_year_econ]
                
                if not latest_job_data.empty:
                    job_by_country = latest_job_data.groupby('Country')['AI_Job_Percentage'].mean().reset_index()
                    job_by_country = job_by_country.sort_values('AI_Job_Percentage', ascending=False).head(15)
                    
                    st.subheader(f"💼 AI Job Postings by Country ({int(latest_year_econ)})")
                    
                    fig = px.bar(
                        job_by_country,
                        x='Country',
                        y='AI_Job_Percentage',
                        color='AI_Job_Percentage',
                        color_continuous_scale='Blues',
                        title="AI Job Postings as % of Total Job Postings",
                        labels={'AI_Job_Percentage': 'AI Jobs (%)', 'Country': 'Country'}
                    )
                    
                    fig.update_layout(
                        height=500,
                        xaxis_tickangle=45,
                        font=dict(size=12),
                        title_font_size=16,
                        showlegend=False,
                        plot_bgcolor='rgba(0,0,0,0)',
                        paper_bgcolor='rgba(0,0,0,0)'
                    )
                    
                    fig.update_traces(
                        texttemplate='%{y:.2f}%',
                        textposition='outside',
                        hovertemplate='<b>%{x}</b><br>AI Jobs: %{y:.2f}%<extra></extra>'
                    )
                    
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Economy insights
                    top_job_country = job_by_country.iloc[0]
                    st.markdown(f"""
                    <div class="success-box">
                        <h4>💡 Economic Insights</h4>
                        <p>• <strong>{top_job_country['Country']}</strong> leads in AI job postings with {top_job_country['AI_Job_Percentage']:.2f}%</p>
                        <p>• Average AI job posting rate: {job_by_country['AI_Job_Percentage'].mean():.2f}%</p>
                    </div>
                    """, unsafe_allow_html=True)
                
        except Exception as e:
            st.markdown(f"""
            <div class="error-box">
                <h4>⚠️ Economy Data Issue</h4>
                <p>Unable to process economy data: {str(e)}</p>
            </div>
            """, unsafe_allow_html=True)

def create_enhanced_time_series(data):
    """Create enhanced time series analysis with better error handling."""
    st.markdown('<div class="category-header">📈 Temporal Trends Analysis</div>', unsafe_allow_html=True)
    
    public_opinion = data.get('8. Public Opinion')
    economy = data.get('4. Economy')
    
    # Public Opinion Trends
    if public_opinion is not None and not public_opinion.empty:
        try:
            clean_data = public_opinion.dropna(subset=['Year', 'Percentage'])
            
            if not clean_data.empty:
                col1, col2 = st.columns(2)
                
                with col1:
                    # Global trend
                    yearly_sentiment = clean_data.groupby('Year')['Percentage'].mean().reset_index()
                    
                    st.subheader("🌐 Global AI Sentiment Trend")
                    
                    fig = px.line(
                        yearly_sentiment,
                        x='Year',
                        y='Percentage',
                        title="Average AI Sentiment Over Time",
                        markers=True,
                        labels={'Percentage': 'AI Sentiment (%)', 'Year': 'Year'}
                    )
                    
                    fig.update_layout(
                        height=400,
                        font=dict(size=12),
                        title_font_size=14,
                        plot_bgcolor='rgba(0,0,0,0)',
                        paper_bgcolor='rgba(0,0,0,0)'
                    )
                    
                    fig.update_traces(
                        line=dict(width=3, color='#1f77b4'),
                        marker=dict(size=8, color='#ff7f0e'),
                        hovertemplate='<b>Year: %{x}</b><br>Sentiment: %{y:.1f}%<extra></extra>'
                    )
                    
                    st.plotly_chart(fig, use_container_width=True)
                
                with col2:
                    # Country trends
                    top_countries = ['United States', 'China', 'Germany', 'United Kingdom', 'Japan']
                    country_data = clean_data[clean_data['Country'].isin(top_countries)]
                    
                    if not country_data.empty:
                        country_yearly = country_data.groupby(['Year', 'Country'])['Percentage'].mean().reset_index()
                        
                        st.subheader("🏛️ Major Countries Comparison")
                        
                        fig = px.line(
                            country_yearly,
                            x='Year',
                            y='Percentage',
                            color='Country',
                            title="AI Sentiment by Country Over Time",
                            markers=True,
                            labels={'Percentage': 'AI Sentiment (%)', 'Year': 'Year'}
                        )
                        
                        fig.update_layout(
                            height=400,
                            font=dict(size=12),
                            title_font_size=14,
                            plot_bgcolor='rgba(0,0,0,0)',
                            paper_bgcolor='rgba(0,0,0,0)',
                            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
                        )
                        
                        fig.update_traces(
                            line=dict(width=3),
                            marker=dict(size=6),
                            hovertemplate='<b>%{fullData.name}</b><br>Year: %{x}<br>Sentiment: %{y:.1f}%<extra></extra>'
                        )
                        
                        st.plotly_chart(fig, use_container_width=True)
                
        except Exception as e:
            st.markdown(f"""
            <div class="error-box">
                <h4>⚠️ Time Series Data Issue</h4>
                <p>Unable to process time series data: {str(e)}</p>
            </div>
            """, unsafe_allow_html=True)
    
    # Economy trends
    if economy is not None and not economy.empty:
        try:
            econ_clean = economy.dropna(subset=['Year', 'AI_Job_Percentage'])
            
            if not econ_clean.empty:
                job_trends = econ_clean.groupby('Year')['AI_Job_Percentage'].mean().reset_index()
                
                st.subheader("💼 Global AI Job Posting Trends")
                
                fig = px.line(
                    job_trends,
                    x='Year',
                    y='AI_Job_Percentage',
                    title="AI Job Postings as % of Total Jobs Over Time",
                    markers=True,
                    labels={'AI_Job_Percentage': 'AI Jobs (%)', 'Year': 'Year'}
                )
                
                fig.update_layout(
                    height=400,
                    font=dict(size=12),
                    title_font_size=14,
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)'
                )
                
                fig.update_traces(
                    line=dict(width=3, color='#2ca02c'),
                    marker=dict(size=8, color='#d62728'),
                    hovertemplate='<b>Year: %{x}</b><br>AI Jobs: %{y:.2f}%<extra></extra>'
                )
                
                st.plotly_chart(fig, use_container_width=True)
                
        except Exception as e:
            st.markdown(f"""
            <div class="error-box">
                <h4>⚠️ Economy Trends Issue</h4>
                <p>Unable to process economy trends: {str(e)}</p>
            </div>
            """, unsafe_allow_html=True)

def create_enhanced_category_breakdown(data, metadata):
    """Create enhanced category breakdown with better visualizations."""
    st.markdown('<div class="category-header">📊 Data Category Analysis</div>', unsafe_allow_html=True)
    
    # Category statistics
    category_stats = []
    for category, meta in metadata.items():
        category_stats.append({
            'Category': category.replace('1. ', '').replace('2. ', '').replace('3. ', '').replace('4. ', '').replace('5. ', '').replace('6. ', '').replace('7. ', '').replace('8. ', ''),
            'Files': meta['file_count'],
            'Data Points': meta['total_rows'],
            'Countries': len([c for c in meta['countries'] if c and str(c) != 'nan']),
            'Year Range': f"{min(meta['years']) if meta['years'] else 'N/A'}-{max(meta['years']) if meta['years'] else 'N/A'}"
        })
    
    category_df = pd.DataFrame(category_stats)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Data Distribution by Category")
        
        fig = px.pie(
            category_df,
            values='Data Points',
            names='Category',
            title="Distribution of Data Points Across Categories",
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        
        fig.update_layout(
            height=500,
            font=dict(size=12),
            title_font_size=14,
            showlegend=True,
            legend=dict(orientation="v", yanchor="middle", y=0.5, xanchor="left", x=1.05)
        )
        
        fig.update_traces(
            textposition='inside',
            textinfo='percent+label',
            hovertemplate='<b>%{label}</b><br>Data Points: %{value:,}<br>Percentage: %{percent}<extra></extra>'
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("📈 Files vs Data Points")
        
        fig = px.scatter(
            category_df,
            x='Files',
            y='Data Points',
            size='Countries',
            color='Category',
            title="Files vs Data Points by Category",
            labels={'Files': 'Number of Files', 'Data Points': 'Number of Data Points'},
            color_discrete_sequence=px.colors.qualitative.Set2
        )
        
        fig.update_layout(
            height=500,
            font=dict(size=12),
            title_font_size=14,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)'
        )
        
        fig.update_traces(
            hovertemplate='<b>%{customdata[0]}</b><br>Files: %{x}<br>Data Points: %{y:,}<br>Countries: %{marker.size}<extra></extra>'
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    # Enhanced statistics table
    st.subheader("📋 Detailed Category Statistics")
    
    # Style the dataframe
    styled_df = category_df.style.format({
        'Data Points': '{:,}',
        'Files': '{:,}',
        'Countries': '{:,}'
    }).background_gradient(subset=['Data Points'], cmap='Blues')
    
    st.dataframe(styled_df, use_container_width=True)

def create_enhanced_data_explorer(data):
    """Create enhanced data explorer with better filtering."""
    st.markdown('<div class="category-header">🔍 Interactive Data Explorer</div>', unsafe_allow_html=True)
    
    # Category selection with better styling
    col1, col2 = st.columns([2, 1])
    
    with col1:
        selected_category = st.selectbox(
            "🗂️ Select a category to explore:",
            options=list(data.keys()),
            index=7,  # Default to Public Opinion
            help="Choose a data category to explore in detail"
        )
    
    with col2:
        st.markdown("### 📊 Quick Stats")
        if selected_category in data:
            df = data[selected_category]
            st.metric("Total Rows", f"{len(df):,}")
            st.metric("Columns", len(df.columns))
    
    if selected_category and selected_category in data:
        df = data[selected_category]
        
        # Enhanced filtering section
        st.markdown("### 🎛️ Filters")
        filter_col1, filter_col2, filter_col3 = st.columns(3)
        
        with filter_col1:
            # Country filter
            if 'Country' in df.columns:
                unique_countries = df['Country'].dropna().unique()
                unique_countries = [c for c in unique_countries if str(c) != 'nan']
                countries = ['All'] + sorted(unique_countries)
                
                selected_countries = st.multiselect(
                    "🌍 Select Countries:",
                    options=countries,
                    default=['All'],
                    help="Filter data by specific countries"
                )
        
        with filter_col2:
            # Year filter
            if 'Year' in df.columns:
                year_values = df['Year'].dropna()
                numeric_years = pd.to_numeric(year_values, errors='coerce').dropna()
                
                if not numeric_years.empty:
                    min_year, max_year = int(numeric_years.min()), int(numeric_years.max())
                    
                    year_range = st.slider(
                        "📅 Select Year Range:",
                        min_value=min_year,
                        max_value=max_year,
                        value=(min_year, max_year),
                        help="Filter data by year range"
                    )
        
        with filter_col3:
            # Sample size selector
            sample_size = st.selectbox(
                "📊 Display Rows:",
                options=[50, 100, 500, 1000, "All"],
                index=1,
                help="Number of rows to display"
            )
        
        # Apply filters
        filtered_df = df.copy()
        
        # Country filter
        if 'Country' in df.columns and 'All' not in selected_countries:
            filtered_df = filtered_df[filtered_df['Country'].isin(selected_countries)]
        
        # Year filter
        if 'Year' in df.columns and 'year_range' in locals():
            numeric_years = pd.to_numeric(filtered_df['Year'], errors='coerce')
            filtered_df = filtered_df[
                (numeric_years >= year_range[0]) & 
                (numeric_years <= year_range[1])
            ]
        
        # Display results
        st.markdown("### 📋 Filtered Results")
        
        if not filtered_df.empty:
            # Summary metrics
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Filtered Rows", f"{len(filtered_df):,}")
            with col2:
                st.metric("Original Rows", f"{len(df):,}")
            with col3:
                percentage = (len(filtered_df) / len(df)) * 100
                st.metric("Percentage", f"{percentage:.1f}%")
            
            # Display data
            display_df = filtered_df.head(sample_size if sample_size != "All" else len(filtered_df))
            
            st.dataframe(
                display_df,
                use_container_width=True,
                height=400
            )
            
            # Download section
            st.markdown("### 💾 Download Data")
            col1, col2 = st.columns(2)
            
            with col1:
                csv = filtered_df.to_csv(index=False)
                st.download_button(
                    label="📥 Download Filtered Data (CSV)",
                    data=csv,
                    file_name=f"{selected_category.replace(' ', '_')}_filtered.csv",
                    mime="text/csv",
                    help="Download the filtered dataset as CSV"
                )
            
            with col2:
                json_data = filtered_df.to_json(orient='records', indent=2)
                st.download_button(
                    label="📥 Download Filtered Data (JSON)",
                    data=json_data,
                    file_name=f"{selected_category.replace(' ', '_')}_filtered.json",
                    mime="application/json",
                    help="Download the filtered dataset as JSON"
                )
            
        else:
            st.markdown("""
            <div class="error-box">
                <h4>🚫 No Data Found</h4>
                <p>No data matches your current filter criteria. Please adjust your filters and try again.</p>
            </div>
            """, unsafe_allow_html=True)

def main():
    """Enhanced main dashboard function."""
    # Header with animation effect
    st.markdown('<div class="main-header">🤖 AI Usage Analytics Dashboard</div>', unsafe_allow_html=True)
    st.markdown("### 🎯 Stanford AI Index Report 2025 - Interactive Analysis")
    
    # Load data with progress indicator
    with st.spinner("🔄 Loading processed data..."):
        result = load_processed_data()
        if result[0] is None:
            st.stop()
        data, metadata, summary = result
    
    # Enhanced sidebar
    st.sidebar.markdown("## 🧭 Navigation")
    st.sidebar.markdown("---")
    
    page = st.sidebar.radio(
        "Select Analysis:",
        ["🏠 Overview", "🌍 Global Analysis", "📈 Time Trends", "📊 Category Breakdown", "🔍 Data Explorer"],
        help="Navigate between different analysis views"
    )
    
    # Add sidebar info
    st.sidebar.markdown("---")
    st.sidebar.markdown("### ℹ️ About")
    st.sidebar.info(
        "This dashboard analyzes AI usage patterns using the Stanford AI Index Report 2025 dataset. "
        "Navigate through different sections to explore global AI trends, country comparisons, and detailed data."
    )
    
    # Main content routing
    if page == "🏠 Overview":
        create_enhanced_metrics(summary)
        
        st.markdown("## 📋 Data Summary")
        st.markdown("""
        <div class="insight-box">
            <h4>🎯 Dashboard Purpose</h4>
            <p>This dashboard provides comprehensive analysis of AI usage patterns across different dimensions 
            using the Stanford AI Index Report 2025 dataset.</p>
            <p>Explore global trends, country comparisons, temporal analysis, and detailed data insights.</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Key insights
        st.markdown("### 🔍 Key Insights Available:")
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("""
            **🌍 Global Coverage:**
            - Data from 300+ countries and regions
            - Comprehensive geographic analysis
            - Regional trend comparisons
            
            **📊 Multi-dimensional Analysis:**
            - 8 major categories of AI data
            - Research & Development metrics
            - Economic impact indicators
            """)
        
        with col2:
            st.markdown("""
            **📈 Temporal Analysis:**
            - Trends spanning 1995 to 2025
            - Year-over-year comparisons
            - Historical pattern analysis
            
            **🔬 Rich Dataset:**
            - 53,000+ data points analyzed
            - 305 source files processed
            - Interactive filtering capabilities
            """)
        
    elif page == "🌍 Global Analysis":
        create_enhanced_country_analysis(data)
        
    elif page == "📈 Time Trends":
        create_enhanced_time_series(data)
        
    elif page == "📊 Category Breakdown":
        create_enhanced_category_breakdown(data, metadata)
        
    elif page == "🔍 Data Explorer":
        create_enhanced_data_explorer(data)
    
    # Enhanced footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; padding: 2rem; background: linear-gradient(90deg, #f8f9fa, #e9ecef); border-radius: 10px; margin-top: 2rem;">
        <h4>📊 Data Source & Information</h4>
        <p><strong>Data Source:</strong> Stanford AI Index Report 2025</p>
        <p><strong>Dashboard Created:</strong> {}</p>
        <p><strong>Last Updated:</strong> Real-time data processing</p>
        <p>🔗 <a href="https://aiindex.stanford.edu/" target="_blank">Visit Stanford AI Index</a></p>
    </div>
    """.format(datetime.now().strftime("%Y-%m-%d")), unsafe_allow_html=True)

if __name__ == "__main__":
    main()

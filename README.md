# AI Usage Analytics Dashboard 2025

An interactive analytics dashboard for studying AI usage patterns across different industries, countries, age groups, and demographics using the Stanford AI Index Report 2025 dataset.

## 🎯 Project Overview

This dashboard provides comprehensive visual storytelling and analysis of AI adoption patterns worldwide, featuring:

- **Global Coverage**: Data from 300+ countries and regions
- **Temporal Analysis**: Trends spanning from 1995 to 2025
- **Multi-dimensional Analysis**: 8 major categories including Economy, Public Opinion, Research & Development
- **Rich Dataset**: 53,000+ data points from 305 source files
- **Interactive Visualizations**: Dynamic charts, maps, and filtering capabilities

## 📊 Key Features

### 1. Global AI Adoption Analysis
- Country-wise AI sentiment mapping
- AI job posting trends by geographic region
- Interactive world maps showing adoption patterns

### 2. Temporal Trends Analysis
- Time series analysis of AI sentiment evolution
- Economic indicators and job market trends
- Multi-country comparative analysis

### 3. Category Breakdown
- Research and Development insights
- Technical Performance metrics
- Responsible AI initiatives
- Economic impact analysis
- Science and Medicine applications
- Policy and Governance trends
- Education sector adoption
- Public Opinion analysis

### 4. Interactive Data Explorer
- Filter by country, year range, and categories
- Export filtered datasets
- Real-time data visualization updates

## 🚀 Quick Start

### Prerequisites
- Python 3.7 or higher
- pip package manager

### Installation

1. **Clone or download the project files**
   ```bash
   # Ensure you have the Stanford AI Index Report 2025 data in the correct directory
   # The data should be in: "PUBLIC DATA_ 2025 AI Index Report/"
   ```

2. **Install required packages**
   ```bash
   pip install -r requirements.txt
   ```

3. **Process the data**
   ```bash
   python data_processor.py
   ```
   This will:
   - Read all 305 CSV files from the Stanford AI Index Report
   - Clean and standardize the data
   - Create processed datasets in the `processed_data/` directory
   - Generate metadata and summary statistics

4. **Launch the dashboard**
   ```bash
   streamlit run dashboard.py
   ```
   The dashboard will open in your web browser at `http://localhost:8501`

## 📁 Project Structure

```
AI_Usage_Analytics_2025/
├── PUBLIC DATA_ 2025 AI Index Report/    # Original Stanford AI Index data
│   ├── 1. Research and Development/
│   ├── 2. Technical Performance/
│   ├── 3. Responsible AI/
│   ├── 4. Economy/
│   ├── 5. Science and Medicine/
│   ├── 6. Policy and Governance/
│   ├── 7. Education/
│   └── 8. Public Opinion/
├── processed_data/                       # Processed and cleaned datasets
│   ├── *.csv                            # Category-wise processed data
│   ├── metadata.json                    # Data structure metadata
│   └── summary.json                     # Processing summary
├── data_processor.py                    # Data processing pipeline
├── dashboard.py                         # Streamlit dashboard application
├── requirements.txt                     # Python dependencies
└── README.md                           # This file
```

## 🔧 Technical Details

### Data Processing Pipeline
The `data_processor.py` script handles:
- **Multi-encoding support**: Handles various file encodings
- **Column standardization**: Normalizes column names across datasets
- **Data cleaning**: Converts percentages, handles missing values
- **Metadata generation**: Creates comprehensive data catalogs

### Dashboard Architecture
The `dashboard.py` uses:
- **Streamlit**: Web application framework
- **Plotly**: Interactive visualizations
- **Pandas**: Data manipulation and analysis
- **Caching**: Optimized data loading for performance

## 📈 Available Visualizations

### Global Analysis
- **Country Rankings**: Top countries by AI sentiment and adoption
- **World Maps**: Choropleth maps showing global patterns
- **Economic Indicators**: AI job posting percentages by country

### Time Series Analysis
- **Trend Lines**: Multi-year progression of key metrics
- **Comparative Analysis**: Country-by-country comparisons
- **Seasonal Patterns**: Year-over-year changes

### Category Deep Dives
- **Research Metrics**: Publication trends, patent filings
- **Economic Impact**: Job market analysis, investment patterns
- **Public Sentiment**: Trust levels, adoption barriers
- **Policy Landscape**: Regulatory trends, governance initiatives

## 🌍 Data Coverage

### Geographic Coverage
- **300+ Countries and Regions**
- **Major Economies**: US, China, EU, Japan, India, etc.
- **Emerging Markets**: Comprehensive developing nation coverage
- **Regional Analysis**: Continental and sub-regional breakdowns

### Temporal Coverage
- **Historical Data**: Back to 1995 for some metrics
- **Current Analysis**: Up to 2025 data
- **Trend Analysis**: Multi-decade progression tracking

### Thematic Coverage
- **Economic Indicators**: Job markets, investments, productivity
- **Social Metrics**: Public opinion, trust, adoption rates
- **Technical Metrics**: Performance benchmarks, capabilities
- **Policy Metrics**: Regulatory frameworks, governance

## 🔍 Usage Examples

### Analyzing Country Performance
1. Navigate to "Global Analysis"
2. View top-performing countries in AI sentiment
3. Explore the interactive world map
4. Compare economic indicators across regions

### Tracking Temporal Trends
1. Go to "Time Trends"
2. Observe global AI sentiment evolution
3. Compare major countries' trajectories
4. Analyze economic trend patterns

### Exploring Specific Categories
1. Use "Data Explorer"
2. Select category of interest
3. Apply country and year filters
4. Export filtered data for further analysis

## 🚀 Deployment Options

### Local Development
- Run locally using `streamlit run dashboard.py`
- Access at `http://localhost:8501`

### Cloud Deployment
The dashboard can be deployed to:
- **Streamlit Cloud**: Direct GitHub integration
- **Heroku**: Container-based deployment
- **AWS/GCP/Azure**: Cloud platform deployment
- **Docker**: Containerized deployment

### Docker Deployment
```bash
# Build Docker image
docker build -t ai-analytics-dashboard .

# Run container
docker run -p 8501:8501 ai-analytics-dashboard
```

## 📊 Data Sources

**Primary Source**: Stanford AI Index Report 2025
- **Publisher**: Stanford University Human-Centered AI Institute
- **Coverage**: Global AI trends and metrics
- **Update Frequency**: Annual
- **Data Quality**: Peer-reviewed, academically rigorous

## 🤝 Contributing

This is an open-source analytics project. Contributions welcome:

1. **Data Enhancement**: Add new data sources or dimensions
2. **Visualization Improvements**: Create new chart types or interactions
3. **Analysis Features**: Implement advanced analytics capabilities
4. **Performance Optimization**: Improve loading times and responsiveness
5. **Documentation**: Enhance user guides and technical documentation

### Development Setup
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📝 License

This project is open source and available under the MIT License.

## 🙏 Acknowledgments

- **Stanford AI Index Team**: For providing comprehensive AI metrics
- **Streamlit Team**: For the excellent web app framework
- **Plotly Team**: For powerful visualization capabilities
- **Open Source Community**: For the foundational tools and libraries

## 📞 Support

For questions, issues, or contributions:
- Create an issue in the project repository
- Review the documentation and examples
- Check existing discussions and solutions

---

**Built with ❤️ for the AI research and policy community**

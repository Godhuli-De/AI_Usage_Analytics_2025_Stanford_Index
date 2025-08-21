import pandas as pd
import numpy as np
import os
import glob
from pathlib import Path
import json
from typing import Dict, List, Tuple
import warnings
warnings.filterwarnings('ignore')

class AIIndexDataProcessor:
    """
    A comprehensive data processor for Stanford AI Index Report 2025 data.
    Handles reading, cleaning, and consolidating CSV files from multiple categories.
    """
    
    def __init__(self, data_root_path: str = "PUBLIC DATA_ 2025 AI Index Report"):
        self.data_root_path = data_root_path
        self.categories = [
            "1. Research and Development",
            "2. Technical Performance", 
            "3. Responsible AI",
            "4. Economy",
            "5. Science and Medicine",
            "6. Policy and Governance",
            "7. Education",
            "8. Public Opinion"
        ]
        self.consolidated_data = {}
        self.metadata = {}
        
    def discover_data_files(self) -> Dict[str, List[str]]:
        """Discover all CSV files in each category."""
        file_structure = {}
        
        for category in self.categories:
            data_path = os.path.join(self.data_root_path, category, "Data")
            if os.path.exists(data_path):
                csv_files = glob.glob(os.path.join(data_path, "*.csv"))
                file_structure[category] = csv_files
                print(f"Found {len(csv_files)} CSV files in {category}")
            else:
                print(f"Data path not found: {data_path}")
                file_structure[category] = []
                
        return file_structure
    
    def read_csv_with_encoding_fallback(self, file_path: str) -> pd.DataFrame:
        """Read CSV with multiple encoding attempts."""
        encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
        
        for encoding in encodings:
            try:
                df = pd.read_csv(file_path, encoding=encoding)
                return df
            except UnicodeDecodeError:
                continue
            except Exception as e:
                print(f"Error reading {file_path} with {encoding}: {str(e)}")
                continue
        
        print(f"Failed to read {file_path} with any encoding")
        return pd.DataFrame()
    
    def standardize_column_names(self, df: pd.DataFrame) -> pd.DataFrame:
        """Standardize column names across datasets."""
        df = df.copy()
        
        # Common column name mappings
        column_mappings = {
            'Geographic area': 'Country',
            'Geographic Area': 'Country',
            'Country/Region': 'Country',
            'Region': 'Country',
            '% of respondents that "agree"': 'Percentage',
            '% of respondents that "Agree"': 'Percentage',
            'AI job postings (% of all job postings)': 'AI_Job_Percentage',
            'Opinion on products and services using AI': 'Opinion_Category'
        }
        
        # Apply mappings
        df.columns = [column_mappings.get(col, col) for col in df.columns]
        
        # Clean column names
        df.columns = df.columns.str.strip().str.replace(' ', '_').str.replace('"', '')
        
        return df
    
    def clean_percentage_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean and convert percentage values to numeric."""
        df = df.copy()
        
        for col in df.columns:
            if df[col].dtype == 'object':
                # Check if column contains percentage values
                sample_values = df[col].dropna().astype(str).head(10)
                if any('%' in str(val) for val in sample_values):
                    # Remove % and convert to float
                    df[col] = df[col].astype(str).str.replace('%', '').str.replace(',', '')
                    df[col] = pd.to_numeric(df[col], errors='coerce')
        
        return df
    
    def add_metadata(self, df: pd.DataFrame, file_path: str, category: str) -> pd.DataFrame:
        """Add metadata columns to the dataframe."""
        df = df.copy()
        df['Source_File'] = os.path.basename(file_path)
        df['Category'] = category
        df['Figure_ID'] = os.path.basename(file_path).replace('.csv', '')
        
        return df
    
    def process_single_file(self, file_path: str, category: str) -> pd.DataFrame:
        """Process a single CSV file."""
        try:
            # Read the file
            df = self.read_csv_with_encoding_fallback(file_path)
            
            if df.empty:
                return df
            
            # Standardize column names
            df = self.standardize_column_names(df)
            
            # Clean percentage values
            df = self.clean_percentage_values(df)
            
            # Add metadata
            df = self.add_metadata(df, file_path, category)
            
            print(f"Processed {os.path.basename(file_path)}: {len(df)} rows, {len(df.columns)} columns")
            
            return df
            
        except Exception as e:
            print(f"Error processing {file_path}: {str(e)}")
            return pd.DataFrame()
    
    def process_all_data(self) -> Dict[str, pd.DataFrame]:
        """Process all CSV files and return consolidated data by category."""
        file_structure = self.discover_data_files()
        
        for category, files in file_structure.items():
            category_data = []
            
            for file_path in files:
                df = self.process_single_file(file_path, category)
                if not df.empty:
                    category_data.append(df)
            
            if category_data:
                # Concatenate all files in this category
                consolidated_df = pd.concat(category_data, ignore_index=True, sort=False)
                self.consolidated_data[category] = consolidated_df
                
                # Store metadata
                years_list = []
                if 'Year' in consolidated_df.columns:
                    # Convert years to numeric, filter out non-numeric values
                    year_values = pd.to_numeric(consolidated_df['Year'], errors='coerce').dropna()
                    if not year_values.empty:
                        years_list = sorted(year_values.unique().tolist())
                
                self.metadata[category] = {
                    'file_count': len(files),
                    'total_rows': len(consolidated_df),
                    'columns': list(consolidated_df.columns),
                    'countries': consolidated_df['Country'].unique().tolist() if 'Country' in consolidated_df.columns else [],
                    'years': years_list
                }
                
                print(f"\n{category}: {len(consolidated_df)} total rows from {len(files)} files")
        
        return self.consolidated_data
    
    def get_summary_statistics(self) -> Dict:
        """Generate summary statistics for all processed data."""
        summary = {
            'total_categories': len(self.consolidated_data),
            'total_files_processed': sum(meta['file_count'] for meta in self.metadata.values()),
            'total_rows': sum(meta['total_rows'] for meta in self.metadata.values()),
            'categories': {}
        }
        
        for category, meta in self.metadata.items():
            summary['categories'][category] = meta
        
        return summary
    
    def save_processed_data(self, output_dir: str = "processed_data"):
        """Save processed data to files."""
        os.makedirs(output_dir, exist_ok=True)
        
        # Save each category as separate CSV
        for category, df in self.consolidated_data.items():
            safe_filename = category.replace(" ", "_").replace(".", "").replace("/", "_")
            output_path = os.path.join(output_dir, f"{safe_filename}.csv")
            df.to_csv(output_path, index=False)
            print(f"Saved {category} data to {output_path}")
        
        # Save metadata
        metadata_path = os.path.join(output_dir, "metadata.json")
        with open(metadata_path, 'w') as f:
            json.dump(self.metadata, f, indent=2, default=str)
        
        # Save summary
        summary_path = os.path.join(output_dir, "summary.json")
        with open(summary_path, 'w') as f:
            json.dump(self.get_summary_statistics(), f, indent=2, default=str)
        
        print(f"Saved metadata to {metadata_path}")
        print(f"Saved summary to {summary_path}")

def main():
    """Main function to run the data processing."""
    print("Starting AI Index Data Processing...")
    print("=" * 50)
    
    # Initialize processor
    processor = AIIndexDataProcessor()
    
    # Process all data
    consolidated_data = processor.process_all_data()
    
    # Print summary
    print("\n" + "=" * 50)
    print("PROCESSING SUMMARY")
    print("=" * 50)
    
    summary = processor.get_summary_statistics()
    print(f"Total categories processed: {summary['total_categories']}")
    print(f"Total files processed: {summary['total_files_processed']}")
    print(f"Total rows: {summary['total_rows']}")
    
    print("\nCategory breakdown:")
    for category, meta in summary['categories'].items():
        print(f"  {category}: {meta['total_rows']} rows, {meta['file_count']} files")
        if meta['countries']:
            print(f"    Countries: {len(meta['countries'])} unique")
        if meta['years']:
            print(f"    Years: {min(meta['years'])}-{max(meta['years'])}")
    
    # Save processed data
    processor.save_processed_data()
    
    print("\nData processing completed successfully!")
    return processor

if __name__ == "__main__":
    processor = main()

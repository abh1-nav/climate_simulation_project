"""
Data processing utilities for climate simulation data
Handles CSV/JSON uploads and data transformation
"""

import pandas as pd
import numpy as np
import json
from typing import Dict, List, Any, Optional, Tuple
import os
from werkzeug.utils import secure_filename

class ClimateDataProcessor:
    """Processes climate data from various sources"""
    
    def __init__(self, upload_folder: str = 'static/uploads'):
        self.upload_folder = upload_folder
        self.supported_formats = ['csv', 'json', 'txt']
        
    def process_uploaded_file(self, file_path: str) -> Dict[str, Any]:
        """
        Process an uploaded climate data file
        
        Args:
            file_path: Path to the uploaded file
            
        Returns:
            Dictionary containing processed data and metadata
        """
        try:
            file_extension = file_path.split('.')[-1].lower()
            
            if file_extension == 'csv':
                return self._process_csv_file(file_path)
            elif file_extension == 'json':
                return self._process_json_file(file_path)
            elif file_extension == 'txt':
                return self._process_text_file(file_path)
            else:
                raise ValueError(f"Unsupported file format: {file_extension}")
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'data': None,
                'metadata': {}
            }
    
    def _process_csv_file(self, file_path: str) -> Dict[str, Any]:
        """Process CSV climate data file"""
        try:
            # Try different encodings
            encodings = ['utf-8', 'latin-1', 'iso-8859-1']
            df = None
            
            for encoding in encodings:
                try:
                    df = pd.read_csv(file_path, encoding=encoding)
                    break
                except UnicodeDecodeError:
                    continue
            
            if df is None:
                raise ValueError("Could not read CSV file with supported encodings")
            
            # Detect climate-related columns
            climate_columns = self._detect_climate_columns(df.columns.tolist())
            
            # Clean and standardize data
            processed_data = self._clean_dataframe(df)
            
            # Generate summary statistics
            summary_stats = self._generate_summary_stats(processed_data, climate_columns)
            
            # Convert to JSON-serializable format
            data_dict = processed_data.to_dict('records')
            
            return {
                'success': True,
                'data': data_dict,
                'metadata': {
                    'file_type': 'csv',
                    'rows': len(processed_data),
                    'columns': list(processed_data.columns),
                    'climate_columns': climate_columns,
                    'summary_stats': summary_stats,
                    'data_types': processed_data.dtypes.to_dict()
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f"CSV processing error: {str(e)}",
                'data': None,
                'metadata': {}
            }
    
    def _process_json_file(self, file_path: str) -> Dict[str, Any]:
        """Process JSON climate data file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Convert to DataFrame if possible
            if isinstance(data, list) and len(data) > 0 and isinstance(data[0], dict):
                df = pd.DataFrame(data)
                climate_columns = self._detect_climate_columns(df.columns.tolist())
                processed_data = self._clean_dataframe(df)
                summary_stats = self._generate_summary_stats(processed_data, climate_columns)
                
                return {
                    'success': True,
                    'data': data,
                    'metadata': {
                        'file_type': 'json',
                        'rows': len(data),
                        'climate_columns': climate_columns,
                        'summary_stats': summary_stats,
                        'structure': 'array_of_objects'
                    }
                }
            else:
                # Handle other JSON structures
                return {
                    'success': True,
                    'data': data,
                    'metadata': {
                        'file_type': 'json',
                        'structure': type(data).__name__,
                        'keys': list(data.keys()) if isinstance(data, dict) else None
                    }
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f"JSON processing error: {str(e)}",
                'data': None,
                'metadata': {}
            }
    
    def _process_text_file(self, file_path: str) -> Dict[str, Any]:
        """Process text file with climate data"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Try to detect if it's structured data
            lines = content.split('\n')
            
            # Check if it looks like CSV data
            if ',' in lines[0] and len(lines) > 1:
                # Save as temporary CSV and process
                temp_csv = file_path.replace('.txt', '_temp.csv')
                with open(temp_csv, 'w', encoding='utf-8') as f:
                    f.write(content)
                result = self._process_csv_file(temp_csv)
                os.remove(temp_csv)  # Clean up
                return result
            
            # Otherwise, treat as plain text
            return {
                'success': True,
                'data': {'content': content, 'lines': lines},
                'metadata': {
                    'file_type': 'text',
                    'line_count': len(lines),
                    'character_count': len(content)
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f"Text processing error: {str(e)}",
                'data': None,
                'metadata': {}
            }
    
    def _detect_climate_columns(self, columns: List[str]) -> Dict[str, List[str]]:
        """Detect climate-related columns in the dataset"""
        climate_keywords = {
            'temperature': ['temp', 'temperature', 'celsius', 'fahrenheit', 'kelvin'],
            'precipitation': ['precip', 'rainfall', 'rain', 'snow', 'precipitation'],
            'humidity': ['humidity', 'humid', 'moisture'],
            'pressure': ['pressure', 'press', 'atm', 'atmospheric'],
            'wind': ['wind', 'speed', 'velocity', 'direction'],
            'co2': ['co2', 'carbon', 'dioxide', 'emission'],
            'date_time': ['date', 'time', 'timestamp', 'year', 'month', 'day'],
            'location': ['lat', 'lon', 'latitude', 'longitude', 'location', 'station', 'city']
        }
        
        detected_columns = {category: [] for category in climate_keywords.keys()}
        
        for column in columns:
            column_lower = column.lower()
            for category, keywords in climate_keywords.items():
                if any(keyword in column_lower for keyword in keywords):
                    detected_columns[category].append(column)
        
        # Remove empty categories
        return {k: v for k, v in detected_columns.items() if v}
    
    def _clean_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean and standardize DataFrame"""
        # Make a copy to avoid modifying original
        cleaned_df = df.copy()
        
        # Remove completely empty rows and columns
        cleaned_df = cleaned_df.dropna(how='all').dropna(axis=1, how='all')
        
        # Convert numeric columns
        for column in cleaned_df.columns:
            # Try to convert to numeric if it looks like numeric data
            if cleaned_df[column].dtype == 'object':
                # Remove common non-numeric characters and try conversion
                cleaned_series = cleaned_df[column].astype(str).str.replace('[^0-9.-]', '', regex=True)
                try:
                    numeric_series = pd.to_numeric(cleaned_series, errors='coerce')
                    # If more than 50% of values are numeric, convert the column
                    if numeric_series.notna().sum() > len(cleaned_series) * 0.5:
                        cleaned_df[column] = numeric_series
                except:
                    pass
        
        # Handle date columns
        date_columns = [col for col in cleaned_df.columns if 'date' in col.lower() or 'time' in col.lower()]
        for col in date_columns:
            try:
                cleaned_df[col] = pd.to_datetime(cleaned_df[col], errors='coerce')
            except:
                pass
        
        return cleaned_df
    
    def _generate_summary_stats(self, df: pd.DataFrame, climate_columns: Dict[str, List[str]]) -> Dict[str, Any]:
        """Generate summary statistics for the dataset"""
        summary = {
            'total_rows': len(df),
            'total_columns': len(df.columns),
            'numeric_columns': [],
            'date_columns': [],
            'categorical_columns': []
        }
        
        # Categorize columns by type
        for column in df.columns:
            if pd.api.types.is_numeric_dtype(df[column]):
                summary['numeric_columns'].append({
                    'name': column,
                    'mean': float(df[column].mean()) if not df[column].isna().all() else None,
                    'std': float(df[column].std()) if not df[column].isna().all() else None,
                    'min': float(df[column].min()) if not df[column].isna().all() else None,
                    'max': float(df[column].max()) if not df[column].isna().all() else None,
                    'null_count': int(df[column].isna().sum())
                })
            elif pd.api.types.is_datetime64_any_dtype(df[column]):
                summary['date_columns'].append({
                    'name': column,
                    'min_date': str(df[column].min()) if not df[column].isna().all() else None,
                    'max_date': str(df[column].max()) if not df[column].isna().all() else None,
                    'null_count': int(df[column].isna().sum())
                })
            else:
                summary['categorical_columns'].append({
                    'name': column,
                    'unique_values': int(df[column].nunique()),
                    'most_common': str(df[column].mode().iloc[0]) if len(df[column].mode()) > 0 else None,
                    'null_count': int(df[column].isna().sum())
                })
        
        return summary
    
    def convert_to_simulation_format(self, processed_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Convert processed data to format suitable for simulation
        
        Args:
            processed_data: Output from process_uploaded_file
            
        Returns:
            Data formatted for simulation use
        """
        if not processed_data['success']:
            return None
        
        try:
            data = processed_data['data']
            metadata = processed_data['metadata']
            climate_columns = metadata.get('climate_columns', {})
            
            # Create time series data structure
            simulation_data = {
                'time_series': [],
                'spatial_data': [],
                'parameters': {}
            }
            
            # Process time series data
            if isinstance(data, list) and len(data) > 0:
                # Extract time series
                for record in data:
                    time_point = {}
                    
                    # Extract climate variables
                    for category, columns in climate_columns.items():
                        if columns:
                            # Use first column of each category
                            col_name = columns[0]
                            if col_name in record:
                                time_point[category] = record[col_name]
                    
                    if time_point:
                        simulation_data['time_series'].append(time_point)
            
            # Extract parameters for simulation initialization
            if 'summary_stats' in metadata:
                numeric_cols = metadata['summary_stats'].get('numeric_columns', [])
                for col_info in numeric_cols:
                    col_name = col_info['name'].lower()
                    if 'temp' in col_name:
                        simulation_data['parameters']['initial_temperature'] = col_info.get('mean', 15.0)
                    elif 'co2' in col_name:
                        simulation_data['parameters']['initial_co2'] = col_info.get('mean', 400.0)
            
            return simulation_data
            
        except Exception as e:
            print(f"Error converting to simulation format: {e}")
            return None
    
    def save_processed_data(self, processed_data: Dict[str, Any], filename: str) -> str:
        """Save processed data to file"""
        try:
            output_path = os.path.join(self.upload_folder, f"processed_{filename}.json")
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(processed_data, f, indent=2, default=str)
            
            return output_path
            
        except Exception as e:
            raise Exception(f"Error saving processed data: {e}")

# Stock Analysis Dashboard

## Overview

A comprehensive stock market analysis application built with Streamlit that provides real-time stock data visualization and technical analysis. The dashboard allows users to search for stocks, view detailed financial information, and analyze stock performance through interactive charts and technical indicators. The application leverages the Yahoo Finance API to fetch live market data and presents it through a modern, dark-themed interface with professional visualizations using Plotly.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit web application framework for rapid dashboard development
- **UI Components**: Wide layout configuration with expandable sidebar for user inputs
- **Styling**: Custom CSS with dark theme, professional color scheme, and Google Fonts integration
- **Responsive Design**: Modern card-based layouts with consistent spacing and typography

### Visualization Layer
- **Charting Library**: Plotly for interactive financial charts including candlestick, line charts, and subplots
- **Chart Types**: Support for multiple visualization types including price movements, volume analysis, and technical indicators
- **Interactive Features**: Hover tooltips, zoom capabilities, and responsive chart resizing

### Data Processing
- **Stock Data Source**: Yahoo Finance API integration through yfinance library
- **Data Transformation**: Pandas for data manipulation and numerical analysis
- **Technical Analysis**: Custom utility functions for calculating financial metrics and technical indicators
- **Caching Strategy**: Streamlit's built-in caching for improved performance on repeated data requests

### Utility Layer
- **Data Formatting**: Specialized functions for currency and percentage formatting with appropriate scaling (K, M, B, T)
- **Stock Information**: Comprehensive stock data extraction including price, market cap, volume, and financial ratios
- **Error Handling**: Graceful handling of missing data and API failures with fallback displays
- **Type Safety**: Type hints throughout utility functions for better code maintainability

### Application Structure
- **Modular Design**: Separation of concerns with distinct files for main application, styling, and utilities
- **Configuration Management**: Centralized page configuration with custom icons and layout settings
- **State Management**: Streamlit's session state for maintaining user selections and data persistence

## External Dependencies

### Core Libraries
- **streamlit**: Web application framework for the dashboard interface
- **yfinance**: Yahoo Finance API client for real-time stock data retrieval
- **pandas**: Data manipulation and analysis library
- **numpy**: Numerical computing for mathematical operations
- **plotly**: Interactive visualization library for financial charts

### Visualization and UI
- **plotly.graph_objects**: Low-level plotting interface for custom chart creation
- **plotly.express**: High-level plotting interface for rapid chart generation
- **plotly.subplots**: Multi-panel chart layouts for comprehensive analysis

### Data Sources
- **Yahoo Finance API**: Primary data source for stock prices, company information, and financial metrics
- **Google Fonts**: External font resources for improved typography (Roboto and Fira Sans)

### Development Dependencies
- **datetime**: Built-in Python library for date and time operations
- **io**: Built-in Python library for input/output operations
- **typing**: Built-in Python library for type hints and annotations
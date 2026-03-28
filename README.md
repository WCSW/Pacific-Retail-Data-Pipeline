# Pacific Retail: End-to-End Cloud Data Engineering Pipeline

Multi-format ingestion and analytics with Azure Data Factory, Azure Data Lake Storage, Snowflake, and Streamlit.

## Project Overview

Pacific Retail is a global e-commerce company operating across 15 countries in North America and Europe. As data volumes grew, the business faced several operational problems:

- customer, product, and transaction data were split across separate systems
- reporting pipelines introduced roughly 24-hour delays
- source data arrived in multiple formats with inconsistent quality
- the legacy warehouse struggled during peak sales periods

This project implements a cloud-native ELT pipeline on Snowflake to centralize those datasets into a single analytical platform. Data is landed in Azure storage, loaded into Snowflake raw tables, incrementally transformed through medallion layers, and exposed to business users through analytical views and a Streamlit dashboard.

The solution is designed around the Pacific Retail use case described in the project source material:

- 5 million+ active customers
- 100,000+ products
- 15-country retail footprint
- support for CSV, JSON, and Parquet source formats

## High-Level Architecture

![Pacific Retail Architecture](architecture/architecture_diag.png)

### Data Flow

1. CRM, inventory, and e-commerce systems generate customer, product, and order data.
2. Azure Data Factory lands source files in Azure Data Lake Storage.
3. Snowflake uses a storage integration and external stage to read data from ADLS.
4. `COPY INTO` loads raw records into the Bronze layer.
5. Streams capture incremental changes from raw tables.
6. Stored procedures and tasks merge cleansed data into the Silver layer.
7. Gold-layer views provide query-ready business datasets for analytics and dashboards.
8. Streamlit reads Gold views directly for reporting and exploration.

## Technical Architecture

The project follows a medallion-style ELT design inside Snowflake:

- `AZURE_DATA`: Bronze-style raw ingestion layer for source-aligned tables and streams
- `AZURE_TL_DATA`: Silver-style transformed layer for cleaned, validated, and standardized tables
- `AZURE_FINAL_DATA`: Gold analytical layer for business-facing views

### Source and Processing Pattern

- Customer data arrives as CSV
- Product data arrives as JSON
- Order data arrives as Parquet
- Azure Data Factory orchestrates file movement into ADLS
- Snowflake tasks automate scheduled ingestion and transformation
- Snowflake streams support incremental processing from raw to transformed tables

## What Is Implemented in This Repository

This repository contains the working implementation for the Snowflake and dashboard parts of the pipeline:

- Snowflake database and schema setup
- Azure storage integration and external stage creation
- Raw load SQL for customer, product, and order datasets
- Change streams on raw tables
- Silver-layer merge procedures and scheduled tasks
- Gold-layer reporting views
- Streamlit dashboard code that queries Snowflake views directly

### Snowflake Objects Implemented

- Raw tables: `RAW_CUSTOMER`, `RAW_PRODUCT`, `RAW_ORDER`
- Streams: `CUSTOMER_CHANGES_STREAM`, `PRODUCT_CHANGES_STREAM`, `ORDER_CHANGES_STREAM`
- Transformed tables: `CUSTOMER`, `PRODUCT`, `ORDERS`
- Gold views:
  - `VW_DAILY_SALES_ANALYSIS`
  - `VW_CUSTOMER_PRODUCT_AFFINITY`
  - `VW_CUSTOMER_SUMMARY`

## Data Quality and Transformation Logic

The Silver layer applies business rules before records become analytics-ready:

- Customer data:
  - filters null customer IDs and null emails
  - standardizes customer type values such as `REG`, `R`, `PREM`, and `P`
  - validates age range between 18 and 120
  - standardizes gender values
  - resets negative purchase totals to zero

- Product data:
  - resets negative prices to zero
  - resets invalid stock quantities to zero
  - constrains ratings outside the 0 to 5 range

- Order data:
  - filters null transaction IDs
  - filters records with non-positive transaction amounts

## Analytics Layer

The Gold layer exposes business-friendly views for reporting:

- `VW_DAILY_SALES_ANALYSIS`: daily sales, quantity, average price per unit, and average transaction value
- `VW_CUSTOMER_PRODUCT_AFFINITY`: customer buying behavior by product and month
- `VW_CUSTOMER_SUMMARY`: order count, total spend, average order value, and recency

## Streamlit Dashboard

The Streamlit application in [`streamlit_app`](streamlit_app) reads directly from Snowflake Gold views and provides:

- KPI cards for revenue, order count, customer count, and average ticket size
- category and date filters in the sidebar
- monthly revenue trend area chart
- customer segment split pie chart
- top-product performance bar chart
- customer spend vs. purchase frequency scatter plot
- category-by-segment performance heatmap

## Repository Structure

- [`architecture`](architecture): high-level architecture diagram used in the README
- [`data_sources`](data_sources): sample source files for the pipeline
- [`snowflake_sql`](snowflake_sql): Snowflake SQL organized by execution order and layer
- [`snowflake_sql/00_setup`](snowflake_sql/00_setup): database, schema, storage integration, and stage setup
- [`snowflake_sql/10_bronze`](snowflake_sql/10_bronze): raw ingestion and stream creation
- [`snowflake_sql/20_silver`](snowflake_sql/20_silver): transformed tables, procedures, and merge tasks
- [`snowflake_sql/30_gold`](snowflake_sql/30_gold): analytical schema and views
- [`snowflake_sql/90_validation`](snowflake_sql/90_validation): manual checks and validation queries
- [`streamlit_app`](streamlit_app): Streamlit application and Snowflake runtime environment file

## Getting Started

1. Upload the source files into Azure Data Lake Storage under the expected folders.
2. Configure the Azure storage integration and external stage in Snowflake.
3. Run the SQL scripts in [`snowflake_sql/00_setup`](snowflake_sql/00_setup).
4. Run the scripts in [`snowflake_sql/10_bronze`](snowflake_sql/10_bronze).
5. Run the scripts in [`snowflake_sql/20_silver`](snowflake_sql/20_silver).
6. Run the scripts in [`snowflake_sql/30_gold`](snowflake_sql/30_gold).
7. Use [`snowflake_sql/90_validation`](snowflake_sql/90_validation) to manually verify task execution and data movement.
8. Deploy or run the Streamlit app from [`streamlit_app`](streamlit_app).

For SQL execution order, see [`snowflake_sql/README.md`](snowflake_sql/README.md).

## Expected Business Outcomes

The target outcomes for this architecture are:

- reduce reporting delay from roughly 24 hours to near real-time or hourly processing
- create a centralized single source of truth across customer, product, and order domains
- improve reporting consistency across countries and source systems
- support significant data growth without redesigning the warehouse foundation
- provide a base for self-service analytics and future ML use cases

## Notes

- The README now reflects the current repository structure and implemented Snowflake objects.
- The repository includes the architecture diagram under [`architecture`](architecture).
- Dedicated RBAC scripts are not currently included in the repository.

## Author

Channa Sudath Weerakoon  
Software Engineer | Data Engineering & AI Specialist

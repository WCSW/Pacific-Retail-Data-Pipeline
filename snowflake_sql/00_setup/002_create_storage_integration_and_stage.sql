CREATE OR REPLACE STORAGE INTEGRATION azure_pacificretail_integration
TYPE = EXTERNAL_STAGE
STORAGE_PROVIDER = AZURE
ENABLED = TRUE
AZURE_TENANT_ID = 'ADD YOUR AZURE_TENANT_ID'
STORAGE_ALLOWED_LOCATIONS = ('azure://pacificretailstgsl.blob.core.windows.net/landing');

DESCRIBE STORAGE INTEGRATION azure_pacificretail_integration;



USE DATABASE pacificretail_db;
USE SCHEMA AZURE_DATA;

CREATE OR REPLACE STAGE adls_stage
STORAGE_INTEGRATION = azure_pacificretail_integration
URL = 'azure://pacificretailstgsl.blob.core.windows.net/landing';

ls @adls_stage

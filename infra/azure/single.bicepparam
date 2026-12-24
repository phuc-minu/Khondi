using './main.bicep'

param location = 'eastus'
param nameSuffix = readEnvironmentVariable('KHONDI_SUFFIX')
param postgresAdminLogin = 'khondiadmin'
param postgresAdminPassword = readEnvironmentVariable('KHONDI_PG_ADMIN_PASSWORD')
param budgetStart = readEnvironmentVariable('KHONDI_BUDGET_START')
param alertEmail = readEnvironmentVariable('KHONDI_ALERT_EMAIL')

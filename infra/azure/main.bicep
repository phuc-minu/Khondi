targetScope = 'resourceGroup'

@description('Azure region for the Khondi environment.')
param location string = 'westus3'
@description('Short environment name used in resource names and tags.')
param environmentName string = 'single'
@description('Unique suffix for globally unique resource names.')
@minLength(4)
@maxLength(10)
param nameSuffix string
@description('PostgreSQL administrator login.')
param postgresAdminLogin string
@secure()
@description('PostgreSQL administrator password. Supply only at deployment time.')
param postgresAdminPassword string
@description('First day of the initial billing month in UTC. Keep stable on updates.')
param budgetStart string

@minLength(1)
param alertEmail string

var tags = {
  app: 'khondi'
  environment: environmentName
  owner: 'phuc'
  managedBy: 'bicep'
  budgetTarget: '75-usd'
}
var acrName = 'khondi${nameSuffix}acr'
var logName = 'khondi-${environmentName}-logs'
var appInsightsName = 'khondi-${environmentName}-insights'
var keyVaultName = 'khondi-${nameSuffix}-kv'
var managedEnvironmentName = 'khondi-${environmentName}'
var postgresName = 'khondi-${nameSuffix}-pg'
// The database and the apps share this network. A database cannot move between public and
// private access after it is created.
resource network 'Microsoft.Network/virtualNetworks@2024-05-01' = {
  name: 'khondi-${environmentName}-vnet'
  location: location
  properties: {
    addressSpace: { addressPrefixes: ['10.0.0.0/24'] }
    subnets: [
      {
        name: 'apps'
        properties: {
          addressPrefix: '10.0.0.0/27'
          delegations: [
            {
              name: 'apps'
              properties: { serviceName: 'Microsoft.App/environments' }
            }
          ]
        }
      }
      {
        name: 'database'
        properties: {
          addressPrefix: '10.0.0.32/28'
          // Azure adds this for backups. Declared so a redeployment does not remove it.
          serviceEndpoints: [
            { service: 'Microsoft.Storage' }
          ]
          delegations: [
            {
              name: 'database'
              properties: { serviceName: 'Microsoft.DBforPostgreSQL/flexibleServers' }
            }
          ]
        }
      }
    ]
  }
  tags: tags
}

resource databaseZone 'Microsoft.Network/privateDnsZones@2020-06-01' = {
  name: '${nameSuffix}.private.postgres.database.azure.com'
  location: 'global'
  tags: tags
}

resource databaseZoneLink 'Microsoft.Network/privateDnsZones/virtualNetworkLinks@2020-06-01' = {
  parent: databaseZone
  name: 'khondi-${environmentName}'
  location: 'global'
  properties: {
    registrationEnabled: false
    virtualNetwork: { id: network.id }
  }
}

resource acr 'Microsoft.ContainerRegistry/registries@2023-07-01' = {
  name: acrName
  location: location
  sku: { name: 'Basic' }
  properties: {
    adminUserEnabled: false
    publicNetworkAccess: 'Enabled'
  }
  tags: tags
}

resource logAnalytics 'Microsoft.OperationalInsights/workspaces@2023-09-01' = {
  name: logName
  location: location
  properties: {
    sku: { name: 'PerGB2018' }
    retentionInDays: 30
    publicNetworkAccessForIngestion: 'Enabled'
    publicNetworkAccessForQuery: 'Enabled'
  }
  tags: tags
}

resource appInsights 'Microsoft.Insights/components@2020-02-02' = {
  name: appInsightsName
  location: location
  kind: 'web'
  properties: {
    Application_Type: 'web'
    WorkspaceResourceId: logAnalytics.id
    RetentionInDays: 30
  }
  tags: tags
}

resource keyVault 'Microsoft.KeyVault/vaults@2023-07-01' = {
  name: keyVaultName
  location: location
  properties: {
    tenantId: subscription().tenantId
    sku: {
      family: 'A'
      name: 'standard'
    }
    enableRbacAuthorization: true
    softDeleteRetentionInDays: 7
    publicNetworkAccess: 'Enabled'
  }
  tags: tags
}

resource postgres 'Microsoft.DBforPostgreSQL/flexibleServers@2024-08-01' = {
  name: postgresName
  location: location
  sku: {
    name: 'Standard_B1ms'
    tier: 'Burstable'
  }
  properties: {
    administratorLogin: postgresAdminLogin
    administratorLoginPassword: postgresAdminPassword
    version: '16'
    storage: {
      storageSizeGB: 32
      autoGrow: 'Disabled'
      type: 'Premium_LRS'
    }
    backup: {
      backupRetentionDays: 7
      geoRedundantBackup: 'Disabled'
    }
    highAvailability: { mode: 'Disabled' }
    network: {
      publicNetworkAccess: 'Disabled'
      delegatedSubnetResourceId: resourceId('Microsoft.Network/virtualNetworks/subnets', network.name, 'database')
      privateDnsZoneArmResourceId: databaseZone.id
    }
  }
  tags: tags
  dependsOn: [databaseZoneLink]
}

resource database 'Microsoft.DBforPostgreSQL/flexibleServers/databases@2024-08-01' = {
  parent: postgres
  name: 'khondi'
  properties: {
    charset: 'UTF8'
    collation: 'en_US.utf8'
  }
}

resource managedEnvironment 'Microsoft.App/managedEnvironments@2024-03-01' = {
  name: managedEnvironmentName
  location: location
  properties: {
    workloadProfiles: [
      {
        name: 'Consumption'
        workloadProfileType: 'Consumption'
      }
    ]
    vnetConfiguration: {
      infrastructureSubnetId: resourceId('Microsoft.Network/virtualNetworks/subnets', network.name, 'apps')
      internal: false
    }
    appLogsConfiguration: {
      destination: 'log-analytics'
      logAnalyticsConfiguration: {
        customerId: logAnalytics.properties.customerId
        sharedKey: logAnalytics.listKeys().primarySharedKey
      }
    }
  }
  tags: tags
}

// One budget per threshold avoids rounding dollar amounts to percentages.
resource budgets 'Microsoft.Consumption/budgets@2023-05-01' = [for amount in [75, 90, 100]: {
  name: 'khondi-${amount}-monthly'
  properties: {
    category: 'Cost'
    amount: amount
    timeGrain: 'Monthly'
    timePeriod: { startDate: budgetStart }
    notifications: {
      actual: {
        enabled: true
        operator: 'GreaterThanOrEqualTo'
        threshold: 100
        contactEmails: [alertEmail]
      }
    }
  }
}]

output registry string = acr.name
output vault string = keyVault.name
output environment string = managedEnvironment.name
output databaseHost string = postgres.properties.fullyQualifiedDomainName
output databaseAdmin string = postgresAdminLogin
output ingressIp string = managedEnvironment.properties.staticIp

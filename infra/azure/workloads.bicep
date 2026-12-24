param location string = 'eastus'
param registry string
param vault string
param environmentName string
param domain string = 'khondi.com'
@allowed(['default', 'verify', 'tls'])
param domainStage string = 'default'
@minLength(64)
@maxLength(64)
param apiSha256 string
@minLength(64)
@maxLength(64)
param webSha256 string
@allowed(['migration', 'serve'])
param stage string = 'migration'

resource env 'Microsoft.App/managedEnvironments@2024-03-01' existing = {
  name: environmentName
}
resource acr 'Microsoft.ContainerRegistry/registries@2023-07-01' existing = {
  name: registry
}
resource kv 'Microsoft.KeyVault/vaults@2023-07-01' existing = {
  name: vault
}
var domains = [for host in [domain, 'www.${domain}']: {
  name: host
  bindingType: domainStage == 'tls' ? 'SniEnabled' : 'Disabled'
  certificateId: domainStage == 'tls' ? resourceId('Microsoft.App/managedEnvironments/managedCertificates', environmentName, replace(host, '.', '-')) : null
}]

module migrateIdentity './identity.bicep' = {
  name: 'identity-migrate'
  params: {
    location: location
    name: '${environmentName}-migrate-id'
    registry: registry
    vault: vault
    secretNames: ['migrations-database-url']
  }
}
resource migrate 'Microsoft.App/jobs@2024-03-01' = {
  name: '${environmentName}-migrate'
  location: location
  identity: {
    type: 'UserAssigned'
    userAssignedIdentities: {
      '${resourceId('Microsoft.ManagedIdentity/userAssignedIdentities', '${environmentName}-migrate-id')}': {}
    }
  }
  properties: {
    environmentId: env.id
    configuration: {
      triggerType: 'Manual'
      replicaTimeout: 600
      replicaRetryLimit: 0
      manualTriggerConfig: {
        parallelism: 1
        replicaCompletionCount: 1
      }
      registries: [
        {
          server: acr.properties.loginServer
          identity: migrateIdentity.outputs.id
        }
      ]
      secrets: [for key in ['migrations-database-url']: {
        name: key
        identity: migrateIdentity.outputs.id
        keyVaultUrl: '${kv.properties.vaultUri}secrets/${key}'
      }]
    }
    template: {
      containers: [
        {
          name: 'migrate'
          image: '${acr.properties.loginServer}/khondi-api@sha256:${apiSha256}'
          command: ['python', '-m', 'khondi_api.migrate']
          resources: {
            cpu: json('0.25')
            memory: '0.5Gi'
          }
          env: [
            {
              name: 'ENVIRONMENT'
              value: 'dev'
            }
            {
              name: 'MIGRATIONS_DATABASE_URL'
              secretRef: 'migrations-database-url'
            }
          ]
        }
      ]
    }
  }
}

module apiIdentity './identity.bicep' = if (stage == 'serve') {
  name: 'identity-api'
  params: {
    location: location
    name: '${environmentName}-api-id'
    registry: registry
    vault: vault
    secretNames: ['database-url', 'redis-url', 'clerk-jwt-key', 'account-log-hash-key', 'openai-api-key']
  }
}
resource api 'Microsoft.App/containerApps@2024-03-01' = if (stage == 'serve') {
  name: '${environmentName}-api'
  location: location
  identity: {
    type: 'UserAssigned'
    userAssignedIdentities: {
      '${resourceId('Microsoft.ManagedIdentity/userAssignedIdentities', '${environmentName}-api-id')}': {}
    }
  }
  properties: {
    environmentId: env.id
    configuration: {
      ingress: {
        external: false
        allowInsecure: false
        targetPort: 8000
        transport: 'http'
      }
      registries: [
        {
          server: acr.properties.loginServer
          identity: apiIdentity!.outputs.id
        }
      ]
      secrets: [for key in ['database-url', 'redis-url', 'clerk-jwt-key', 'account-log-hash-key', 'openai-api-key']: {
        name: key
        identity: apiIdentity!.outputs.id
        keyVaultUrl: '${kv.properties.vaultUri}secrets/${key}'
      }]
    }
    template: {
      scale: {
        minReplicas: 1
        maxReplicas: 1
      }
      containers: [
        {
          name: 'api'
          image: '${acr.properties.loginServer}/khondi-api@sha256:${apiSha256}'
          probes: [
            {
              type: 'Readiness'
              httpGet: {
                path: '/readyz'
                port: 8000
              }
              periodSeconds: 15
            }
          ]
          resources: {
            cpu: json('0.25')
            memory: '0.5Gi'
          }
          env: [
            {
              name: 'ENVIRONMENT'
              value: 'dev'
            }
            {
              name: 'PORT'
              value: '8000'
            }
            {
              name: 'CLERK_AUTHORIZED_PARTIES'
              value: 'https://${domain},https://www.${domain}'
            }
            {
              name: 'ESTIMATE_PROVIDER'
              value: 'openai'
            }
            {
              name: 'ESTIMATE_MODEL'
              value: 'gpt-6-luna'
            }
            {
              name: 'ESTIMATE_PRICE_INPUT_PER_MTOK_USD'
              value: '0.10'
            }
            {
              name: 'ESTIMATE_PRICE_OUTPUT_PER_MTOK_USD'
              value: '0.50'
            }
            {
              name: 'ESTIMATE_MONTHLY_CAP_USD'
              value: '20'
            }
            {
              name: 'DATABASE_URL'
              secretRef: 'database-url'
            }
            {
              name: 'REDIS_URL'
              secretRef: 'redis-url'
            }
            {
              name: 'CLERK_JWT_KEY'
              secretRef: 'clerk-jwt-key'
            }
            {
              name: 'ACCOUNT_LOG_HASH_KEY'
              secretRef: 'account-log-hash-key'
            }
            {
              name: 'OPENAI_API_KEY'
              secretRef: 'openai-api-key'
            }
          ]
        }
      ]
    }
  }
}

module webIdentity './identity.bicep' = if (stage == 'serve') {
  name: 'identity-web'
  params: {
    location: location
    name: '${environmentName}-web-id'
    registry: registry
    vault: vault
    secretNames: ['clerk-publishable-key', 'clerk-secret-key']
  }
}
resource web 'Microsoft.App/containerApps@2024-03-01' = if (stage == 'serve') {
  name: '${environmentName}-web'
  location: location
  identity: {
    type: 'UserAssigned'
    userAssignedIdentities: {
      '${resourceId('Microsoft.ManagedIdentity/userAssignedIdentities', '${environmentName}-web-id')}': {}
    }
  }
  properties: {
    environmentId: env.id
    configuration: {
      ingress: {
        external: true
        allowInsecure: false
        targetPort: 3000
        transport: 'http'
        customDomains: domainStage == 'default' ? [] : domains
      }
      registries: [
        {
          server: acr.properties.loginServer
          identity: webIdentity!.outputs.id
        }
      ]
      secrets: [for key in ['clerk-publishable-key', 'clerk-secret-key']: {
        name: key
        identity: webIdentity!.outputs.id
        keyVaultUrl: '${kv.properties.vaultUri}secrets/${key}'
      }]
    }
    template: {
      scale: {
        minReplicas: 1
        maxReplicas: 1
      }
      containers: [
        {
          name: 'web'
          image: '${acr.properties.loginServer}/khondi-web@sha256:${webSha256}'
          probes: [
            {
              type: 'Readiness'
              httpGet: {
                path: '/api/healthz'
                port: 3000
              }
              periodSeconds: 15
            }
          ]
          resources: {
            cpu: json('0.25')
            memory: '0.5Gi'
          }
          env: [
            {
              name: 'ENVIRONMENT'
              value: 'dev'
            }
            {
              name: 'PORT'
              value: '3000'
            }
            {
              name: 'API_BASE_URL'
              value: 'https://${api!.properties.configuration.ingress.fqdn}'
            }
            {
              name: 'CLERK_PUBLISHABLE_KEY'
              secretRef: 'clerk-publishable-key'
            }
            {
              name: 'CLERK_SECRET_KEY'
              secretRef: 'clerk-secret-key'
            }
          ]
        }
      ]
    }
  }
}

output hostname string = stage == 'serve' ? web!.properties.configuration.ingress.fqdn : ''
output verification string = stage == 'serve' ? web!.properties.customDomainVerificationId : ''

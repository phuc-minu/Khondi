param location string
param name string
param registry string
param vault string
param secretNames string[]

resource acr 'Microsoft.ContainerRegistry/registries@2023-07-01' existing = {
  name: registry
}
resource kv 'Microsoft.KeyVault/vaults@2023-07-01' existing = {
  name: vault
}
resource secrets 'Microsoft.KeyVault/vaults/secrets@2023-07-01' existing = [for key in secretNames: {
  parent: kv
  name: key
}]
resource identity 'Microsoft.ManagedIdentity/userAssignedIdentities@2023-01-31' = {
  name: name
  location: location
}
var pull = subscriptionResourceId('Microsoft.Authorization/roleDefinitions', '7f951dda-4ed3-4680-a7ca-43fe172d538d')
var readSecret = subscriptionResourceId('Microsoft.Authorization/roleDefinitions', '4633458b-17de-408a-b874-0445c86b69e6')
resource imageAccess 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(acr.id, identity.id, pull)
  scope: acr
  properties: {
    principalId: identity.properties.principalId
    principalType: 'ServicePrincipal'
    roleDefinitionId: pull
  }
}
resource secretAccess 'Microsoft.Authorization/roleAssignments@2022-04-01' = [for (key,i) in secretNames: {
  name: guid(kv.id, key, identity.id, readSecret)
  scope: secrets[i]
  properties: {
    principalId: identity.properties.principalId
    principalType: 'ServicePrincipal'
    roleDefinitionId: readSecret
  }
}]
output id string = identity.id

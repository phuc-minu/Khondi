param location string = 'westus3'
param environmentName string
param domain string = 'khondi.com'
resource env 'Microsoft.App/managedEnvironments@2024-03-01' existing = {
  name: environmentName
}
resource certs 'Microsoft.App/managedEnvironments/managedCertificates@2024-03-01' = [for (host,i) in [domain, 'www.${domain}']: {
  parent: env
  name: replace(host, '.', '-')
  location: location
  properties: {
    subjectName: host
    domainControlValidation: i == 0 ? 'HTTP' : 'CNAME'
  }
}]

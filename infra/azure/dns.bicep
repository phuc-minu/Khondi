// Optional. Only for an existing, delegated Azure DNS zone after record review.
param domain string = 'khondi.com'
param ingressIp string
param hostname string
param verification string

resource zone 'Microsoft.Network/dnsZones@2018-05-01' existing = {
  name: domain
}
resource apex 'Microsoft.Network/dnsZones/A@2018-05-01' = {
  parent: zone
  name: '@'
  properties: {
    TTL: 300
    ARecords: [
      { ipv4Address: ingressIp }
    ]
  }
}
resource www 'Microsoft.Network/dnsZones/CNAME@2018-05-01' = {
  parent: zone
  name: 'www'
  properties: {
    TTL: 300
    CNAMERecord: { cname: hostname }
  }
}
resource validation 'Microsoft.Network/dnsZones/TXT@2018-05-01' = [for label in ['asuid', 'asuid.www']: {
  parent: zone
  name: label
  properties: {
    TTL: 300
    TXTRecords: [
      { value: [verification] }
    ]
  }
}]

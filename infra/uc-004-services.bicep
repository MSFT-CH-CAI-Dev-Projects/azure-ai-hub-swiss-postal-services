param location string
@minLength(13)
@maxLength(13)
param token string
param tags object
@minLength(1)
@maxLength(64)
param deploymentName string
@minValue(1)
param capacity int
@description('One approved egress IPv4 address for the local trial. Empty disables public access.')
@secure()
@maxLength(15)
param trialClientIPv4 string = ''

var documentName = 'docs-${token}'
var draftingName = 'draft-${token}'

@export()
func trialNetwork(ip string) object? =>
  contains(ip, '/') || contains(ip, ':') || ip == '0.0.0.0'
    ? null
    : {
        publicNetworkAccess: empty(ip) ? 'Disabled' : 'Enabled'
        networkAcls: {
          defaultAction: 'Deny'
          bypass: 'None'
          ipRules: empty(ip) ? [] : [{ value: ip }]
          virtualNetworkRules: []
        }
      }

var network = trialNetwork(trialClientIPv4) ?? fail('Use one public IPv4 address for the trial.')
var accountSettings = {
  disableLocalAuth: true
  a365LoggingEnabled: false
  publicNetworkAccess: network.publicNetworkAccess
  networkAcls: network.networkAcls
  restrictOutboundNetworkAccess: true
}

// AVM account 0.19.3 predates the pinned API and lacks storedCompletionsDisabled.
resource documents 'Microsoft.CognitiveServices/accounts@2026-11-01' = {
  name: documentName
  location: location
  tags: tags
  kind: 'FormRecognizer'
  sku: {
    name: 'S0'
  }
  properties: {
    ...accountSettings
    customSubDomainName: documentName
  }
}

resource drafting 'Microsoft.CognitiveServices/accounts@2026-11-01' = {
  name: draftingName
  location: location
  tags: tags
  kind: 'OpenAI'
  sku: {
    name: 'S0'
  }
  properties: {
    ...accountSettings
    customSubDomainName: draftingName
    storedCompletionsDisabled: true
  }
}

resource model 'Microsoft.CognitiveServices/accounts/deployments@2026-11-01' = {
  parent: drafting
  name: deploymentName
  tags: tags
  sku: {
    name: 'Standard'
    capacity: capacity
  }
  properties: {
    model: {
      format: 'OpenAI'
      name: 'gpt-5.1'
      version: '2025-11-13'
    }
    versionUpgradeOption: 'NoAutoUpgrade'
    serviceTier: 'Default'
  }
}

output documentAccount string = documents.name
output draftingAccount string = drafting.name
output documentEndpoint string = documents.properties.endpoint
output draftingEndpoint string = drafting.properties.endpoint
output deployment string = model.name

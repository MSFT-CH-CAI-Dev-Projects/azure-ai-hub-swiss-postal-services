targetScope = 'subscription'
extension graph

@minLength(3)
@maxLength(24)
param environmentName string
param location string
param monthlyBudget string
param startDate string
param alertsGroup string
param alertsName string
param phase 'bootstrap' | 'stage' | 'release'
param digest string = ''

var token = uniqueString(subscription().id, environmentName, location)
var tags = {
  'azd-env-name': environmentName
}
var appName = 'hub-${token}'
var groupName = 'rg-post-hub-${environmentName}'
var platformGroupName = 'rg-post-hub-${environmentName}-platform-${token}'

resource group 'Microsoft.Resources/resourceGroups@2025-04-01' = {
  name: groupName
  location: location
  tags: tags
}

module foundation 'foundation.bicep' = {
  scope: group
  params: {
    location: location
    token: token
    tags: tags
    platformGroupName: platformGroupName
    monthlyBudget: int(monthlyBudget)
    startDate: startDate
    alertsId: resourceId(subscription().subscriptionId, alertsGroup, 'Microsoft.Insights/actionGroups', alertsName)
  }
}

var origin = 'https://${appName}.${foundation.outputs.domain}'
resource registration 'Microsoft.Graph/applications@v1.0' = {
  uniqueName: appName
  displayName: appName
  signInAudience: 'AzureADMyOrg'
  isFallbackPublicClient: false
  publicClient: {
    redirectUris: [
      'http://localhost:8000/auth/callback'
    ]
  }
  web: {
    redirectUris: [
      '${origin}/.auth/login/aad/callback'
    ]
    implicitGrantSettings: {
      enableAccessTokenIssuance: false
      enableIdTokenIssuance: true
    }
  }
  appRoles: [
    {
      id: guid(appName, 'Presenter')
      allowedMemberTypes: [
        'User'
      ]
      displayName: 'Presenter'
      description: 'Present synthetic demonstrations'
      value: 'Presenter'
      isEnabled: true
    }
  ]
}

resource principal 'Microsoft.Graph/servicePrincipals@v1.0' = {
  appId: registration.appId
  accountEnabled: true
  appRoleAssignmentRequired: true
}

module host 'host.bicep' = if (phase != 'bootstrap') {
  scope: group
  params: {
    location: location
    tags: tags
    appName: appName
    origin: origin
    clientId: registration.appId
    environmentId: foundation.outputs.environmentId
    registry: foundation.outputs.registry
    pullIdentity: foundation.outputs.pullIdentity
    reader: foundation.outputs.reader
    vaultName: foundation.outputs.vaultName
    digest: digest
    release: phase == 'release'
  }
  dependsOn: [
    principal
  ]
}

output AZURE_RESOURCE_GROUP string = group.name
output HUB_REGISTRY string = foundation.outputs.registry
output HUB_VAULT_NAME string = foundation.outputs.vaultName
output HUB_CLIENT_ID string = registration.appId
output HUB_ORIGIN string = origin

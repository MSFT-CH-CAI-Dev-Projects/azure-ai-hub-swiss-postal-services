targetScope = 'subscription'
extension graph

import { accountNames } from 'uc-004-services.bicep'

@minLength(3)
@maxLength(24)
param environmentName string
param location string
param monthlyBudget string
param startDate string
param alertsGroup string
param alertsName string
param phase 'bootstrap' | 'stage' | 'release' | 'uc-004-trial'
param digest string = ''
@secure()
@maxLength(15)
param trialClientIPv4 string = ''
@secure()
@maxLength(36)
param trialPrincipalId string = ''
@description('Set to hosted to connect the retained app to UC-004 Azure AI (decision 0010).')
param uc004Ai '' | 'hosted' = ''
@description('The app\'s system-assigned identity, from the stage output. Used on release.')
@maxLength(36)
param hostPrincipalId string = ''

var trial = phase == 'uc-004-trial'
var hostedAi = uc004Ai == 'hosted' && (trial ? fail('Do not combine the trial with hosted AI.') : true)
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

module budget 'budget.bicep' = {
  scope: group
  params: {
    token: token
    monthlyBudget: int(monthlyBudget)
    startDate: startDate
    alertsId: resourceId(subscription().subscriptionId, alertsGroup, 'Microsoft.Insights/actionGroups', alertsName)
  }
}

module trialServices 'uc-004-services.bicep' = if (trial) {
  scope: group
  params: {
    location: location
    token: token
    tags: tags
    deploymentName: 'question-${token}'
    capacity: 10
    trialClientIPv4: empty(trialClientIPv4) ? fail('Missing trial address.') : trialClientIPv4
  }
  dependsOn: [
    budget
  ]
}

// Resolve scopes without runtime output references so ARM can preview both grants.
module trialAccess 'uc-004-access.bicep' = if (trial) {
  scope: group
  params: {
    documentAccount: accountNames(token).documents
    draftingAccount: accountNames(token).drafting
    principalId: trialPrincipalId
    principalType: 'User'
  }
  dependsOn: [
    trialServices
  ]
}

module foundation 'foundation.bicep' = if (!trial) {
  scope: group
  params: {
    location: location
    token: token
    tags: tags
    platformGroupName: platformGroupName
  }
  dependsOn: [
    budget
  ]
}

// Created on bootstrap so stage can read the endpoints from an existing deployment.
module hostedServices 'uc-004-services.bicep' = if (hostedAi) {
  scope: group
  params: {
    location: location
    token: token
    tags: tags
    deploymentName: 'question-${token}'
    capacity: 10
    publicAccess: true
  }
  dependsOn: [
    budget
  ]
}

var origin = trial ? '' : 'https://${appName}.${foundation!.outputs.domain}'
resource registration 'Microsoft.Graph/applications@v1.0' = if (!trial) {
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

resource principal 'Microsoft.Graph/servicePrincipals@v1.0' = if (!trial) {
  appId: registration!.appId
  accountEnabled: true
  appRoleAssignmentRequired: true
}

module host 'host.bicep' = if (!trial && phase != 'bootstrap') {
  scope: group
  params: {
    location: location
    tags: tags
    appName: appName
    origin: origin
    clientId: registration!.appId
    environmentId: foundation!.outputs.environmentId
    registry: foundation!.outputs.registry
    pullIdentity: foundation!.outputs.pullIdentity
    digest: digest
    release: phase == 'release'
    uc004: hostedAi
      ? {
          documentEndpoint: hostedServices!.outputs.documentEndpoint
          draftingEndpoint: hostedServices!.outputs.draftingEndpoint
          deployment: hostedServices!.outputs.deployment
        }
      : null
  }
  dependsOn: [
    principal
  ]
}

// A plain parameter, not a runtime reference or secure value, so what-if shows both grants exactly.
module hostedAccess 'uc-004-access.bicep' = if (hostedAi && phase == 'release') {
  scope: group
  params: {
    documentAccount: accountNames(token).documents
    draftingAccount: accountNames(token).drafting
    servicePrincipalId: hostPrincipalId
    principalType: 'ServicePrincipal'
  }
  dependsOn: [
    host
    hostedServices
  ]
}

output AZURE_RESOURCE_GROUP string = group.name
output HUB_REGISTRY string = trial ? '' : foundation!.outputs.registry
output HUB_CLIENT_ID string = trial ? '' : registration!.appId
output HUB_ORIGIN string = origin
output HUB_TRIAL_DOCUMENT_ENDPOINT string = trial ? trialServices!.outputs.documentEndpoint : ''
output HUB_TRIAL_DRAFTING_ENDPOINT string = trial ? trialServices!.outputs.draftingEndpoint : ''
output HUB_TRIAL_DEPLOYMENT string = trial ? trialServices!.outputs.deployment : ''
output HUB_HOST_PRINCIPAL_ID string = hostedAi && phase != 'bootstrap' ? host!.outputs.principalId : ''

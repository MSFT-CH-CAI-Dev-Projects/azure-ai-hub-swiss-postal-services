param documentAccount string
param draftingAccount string
@description('A developer. Secure, so deployment history keeps no user object ID.')
@secure()
@maxLength(36)
param principalId string = ''
@description('A managed identity. Not secret, so ARM can preview both grants exactly.')
@maxLength(36)
param servicePrincipalId string = ''
param principalType 'ServicePrincipal' | 'User'

var candidate = principalType == 'User' ? principalId : servicePrincipalId
var principal = length(candidate) == 36 && empty(principalType == 'User' ? servicePrincipalId : principalId)
  ? candidate
  : fail('Provide exactly one principal of the selected type.')

resource documents 'Microsoft.CognitiveServices/accounts@2026-11-01' existing = {
  name: documentAccount
}

resource drafting 'Microsoft.CognitiveServices/accounts@2026-11-01' existing = {
  name: draftingAccount
}

resource analyser 'Microsoft.Authorization/roleDefinitions@2022-04-01' = {
  name: guid(resourceGroup().id, 'uc-004-analyse')
  properties: {
    roleName: 'UC-004 analysis ${documentAccount}'
    description: 'Analyse prepared documents and read the analysis results.'
    type: 'CustomRole'
    assignableScopes: [
      resourceGroup().id
    ]
    permissions: [
      {
        actions: []
        dataActions: [
          'Microsoft.CognitiveServices/accounts/FormRecognizer/documentmodels:analyze/action'
          'Microsoft.CognitiveServices/accounts/FormRecognizer/documentmodels/analyzeresults/read'
        ]
      }
    ]
  }
}

resource openAiUser 'Microsoft.Authorization/roleDefinitions@2022-04-01' existing = {
  scope: subscription()
  name: '5e0bd9bd-7b93-4f28-af87-19fc36ad61bd'
}

resource documentGrant 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  scope: documents
  name: getRoleAssignmentName({
    scope: documents.id
    principalId: principal
    roleDefinitionId: analyser.id
  })
  properties: {
    roleDefinitionId: analyser.id
    principalId: principal
    principalType: principalType
  }
}

resource draftingGrant 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  scope: drafting
  name: getRoleAssignmentName({
    scope: drafting.id
    principalId: principal
    roleDefinitionId: openAiUser.id
  })
  properties: {
    roleDefinitionId: openAiUser.id
    principalId: principal
    principalType: principalType
  }
}

param documentAccount string
param draftingAccount string
@secure()
@minLength(36)
@maxLength(36)
param principalId string
param principalType 'ServicePrincipal' | 'User'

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
    principalId: principalId
    roleDefinitionId: analyser.id
  })
  properties: {
    roleDefinitionId: analyser.id
    principalId: principalId
    principalType: principalType
  }
}

resource draftingGrant 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  scope: drafting
  name: getRoleAssignmentName({
    scope: drafting.id
    principalId: principalId
    roleDefinitionId: openAiUser.id
  })
  properties: {
    roleDefinitionId: openAiUser.id
    principalId: principalId
    principalType: principalType
  }
}

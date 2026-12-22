param location string
@minLength(13)
@maxLength(13)
param token string
param tags object
param platformGroupName string
@minValue(1)
param monthlyBudget int
param startDate string
param alertsId string

resource budget 'Microsoft.Consumption/budgets@2024-08-01' = {
  name: 'budget-${token}'
  properties: {
    category: 'Cost'
    amount: monthlyBudget
    timeGrain: 'Monthly'
    timePeriod: {
      startDate: startDate
    }
    notifications: toObject([80, 100], threshold => 'actual-${threshold}', threshold => {
      enabled: true
      operator: 'GreaterThanOrEqualTo'
      threshold: threshold
      thresholdType: 'Actual'
      contactEmails: []
      contactGroups: [
        alertsId
      ]
      contactRoles: [
        'Owner'
      ]
    })
  }
}

module pull 'br/public:avm/res/managed-identity/user-assigned-identity:0.6.0' = {
  params: {
    name: 'pull-${token}'
    location: location
    tags: tags
    enableTelemetry: false
  }
}

module secretReader 'br/public:avm/res/managed-identity/user-assigned-identity:0.6.0' = {
  params: {
    name: 'auth-${token}'
    location: location
    tags: tags
    enableTelemetry: false
  }
}

// AVM 0.9.3 cannot pin the permission mode needed for the AcrPull role.
resource registry 'Microsoft.ContainerRegistry/registries@2026-11-01' = {
  name: 'hub${token}'
  location: location
  tags: tags
  sku: {
    name: 'Basic'
  }
  properties: {
    adminUserEnabled: false
    anonymousPullEnabled: false
    roleAssignmentMode: 'LegacyRegistryPermissions'
    policies: {
      azureADAuthenticationAsArmPolicy: {
        status: 'enabled'
      }
    }
  }

  dependsOn: [
    budget
  ]
}

resource pullGrant 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  scope: registry
  name: guid(registry.id, 'pull-${token}', 'AcrPull')
  properties: {
    roleDefinitionId: subscriptionResourceId(
      'Microsoft.Authorization/roleDefinitions',
      '7f951dda-4ed3-4680-a7ca-43fe172d538d'
    )
    principalType: 'ServicePrincipal'
    principalId: pull.outputs.principalId
  }
}

module vault 'br/public:avm/res/key-vault/vault:0.9.0' = {
  params: {
    name: 'kv-${token}'
    location: location
    tags: tags
    enableTelemetry: false
    sku: 'standard'
    enableRbacAuthorization: true
    enableVaultForDeployment: false
    enableVaultForDiskEncryption: false
    enableVaultForTemplateDeployment: false
    publicNetworkAccess: 'Enabled'
    networkAcls: {
      defaultAction: 'Allow'
      bypass: 'None'
    }
  }
  dependsOn: [
    budget
  ]
}

// The managed environment AVM does not expose the 'none' log destination.
resource environment 'Microsoft.App/managedEnvironments@2026-07-01' = {
  name: 'env-${token}'
  location: location
  tags: tags
  properties: {
    infrastructureResourceGroup: platformGroupName
    appLogsConfiguration: {
      destination: 'none'
    }
    workloadProfiles: [
      {
        name: 'Consumption'
        workloadProfileType: 'Consumption'
      }
    ]
  }
  dependsOn: [
    budget
  ]
}

output domain string = environment.properties.defaultDomain
output environmentId string = environment.id
output registry string = registry.properties.loginServer
output vaultName string = vault.outputs.name
output pullIdentity string = pull.outputs.resourceId
output reader object = {
  id: secretReader.outputs.resourceId
  principal: secretReader.outputs.principalId
}

param appName string
param location string
param tags object
param origin string
param clientId string
param environmentId string
param registry string
param pullIdentity string
param reader object
param vaultName string
@minLength(71)
@maxLength(71)
param digest string
param release bool

var issuer = '${environment().authentication.loginEndpoint}${tenant().tenantId}/v2.0'
var secretName = 'entra-sign-in'
var image = '${registry}/hub@${digest}'
resource vault 'Microsoft.KeyVault/vaults@2026-05-15' existing = {
  name: vaultName
}
resource credential 'Microsoft.KeyVault/vaults/secrets@2026-05-15' existing = {
  parent: vault
  name: secretName
}
resource readCredential 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  scope: credential
  name: guid(credential.id, reader.id, 'Key Vault Secrets User')
  properties: {
    roleDefinitionId: subscriptionResourceId(
      'Microsoft.Authorization/roleDefinitions',
      '4633458b-17de-408a-b874-0445c86b69e6'
    )
    principalId: reader.principal
    principalType: 'ServicePrincipal'
  }
}

// On release read back the *existing* authentication boundary before enabling HTTP.
module gate 'check-auth.bicep' = if (release) {
  params: {
    appName: appName
    clientId: clientId
    issuer: issuer
    secretName: secretName
    image: image
  }
}

resource app 'Microsoft.App/containerApps@2026-07-01' = {
  name: appName
  location: location
  tags: tags
  identity: {
    type: 'SystemAssigned, UserAssigned'
    userAssignedIdentities: {
      '${pullIdentity}': {}
      '${reader.id}': {}
    }
  }
  properties: {
    environmentId: environmentId
    workloadProfileName: 'Consumption'
    configuration: {
      activeRevisionsMode: 'Single'
      ingress: release
        ? {
            external: gate!.outputs.protected
            allowInsecure: false
            targetPort: 8000
            transport: 'http'
          }
        : null
      registries: [
        {
          server: registry
          identity: pullIdentity
        }
      ]
      secrets: [
        {
          name: secretName
          keyVaultUrl: '${vault.properties.vaultUri}secrets/${secretName}'
          identity: reader.id
        }
      ]
      identitySettings: [
        {
          identity: pullIdentity
          lifecycle: 'None'
        }
        {
          identity: reader.id
          lifecycle: 'None'
        }
      ]
    }
    template: {
      scale: {
        minReplicas: 0
        maxReplicas: 1
      }
      containers: [
        {
          name: 'hub'
          image: image
          resources: {
            cpu: json('0.5')
            memory: '1Gi'
          }
          env: [
            { name: 'HUB_AUTH_MODE', value: 'container-apps' }
            { name: 'HUB_CLIENT_ID', value: clientId }
            { name: 'HUB_ORIGIN', value: origin }
            { name: 'AZURE_TENANT_ID', value: tenant().tenantId }
          ]
          probes: [
            {
              type: 'Readiness'
              tcpSocket: {
                port: 8000
              }
            }
          ]
        }
      ]
    }
  }
  dependsOn: [
    readCredential
  ]
}

resource auth 'Microsoft.App/containerApps/authConfigs@2026-07-01' = {
  parent: app
  name: 'current'
  properties: {
    platform: {
      enabled: true
    }
    globalValidation: {
      unauthenticatedClientAction: 'RedirectToLoginPage'
      excludedPaths: []
    }
    httpSettings: {
      requireHttps: true
    }
    identityProviders: {
      azureActiveDirectory: {
        enabled: true
        registration: {
          clientId: clientId
          clientSecretSettingName: secretName
          openIdIssuer: issuer
        }
        validation: {
          allowedAudiences: [
            clientId
          ]
        }
      }
    }
  }
}

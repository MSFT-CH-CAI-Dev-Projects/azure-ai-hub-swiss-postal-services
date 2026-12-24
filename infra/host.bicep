param appName string
param location string
param tags object
param origin string
param clientId string
param environmentId string
param registry string
param pullIdentity string
@minLength(71)
@maxLength(71)
param digest string
param release bool
@description('UC-004 Azure AI settings for the hosted option (decision 0010).')
param uc004 {
  documentEndpoint: string
  draftingEndpoint: string
  deployment: string
}?

var issuer = '${environment().authentication.loginEndpoint}${tenant().tenantId}/v2.0'
var image = '${registry}/hub@${digest}'

// On release read back the *existing* authentication boundary before enabling HTTP.
module gate 'check-auth.bicep' = if (release) {
  params: {
    appName: appName
    clientId: clientId
    issuer: issuer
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
      identitySettings: [
        {
          identity: pullIdentity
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
            ...(uc004 == null
              ? []
              : [
                  { name: 'UC004_DOCUMENT_ENDPOINT', value: uc004!.documentEndpoint }
                  { name: 'UC004_DRAFT_ENDPOINT', value: uc004!.draftingEndpoint }
                  { name: 'UC004_DRAFT_DEPLOYMENT', value: uc004!.deployment }
                ])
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
}

// No client secret: sign-in uses the ID-token flow that the registration allows (decision 0008).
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

output principalId string = app.identity.principalId

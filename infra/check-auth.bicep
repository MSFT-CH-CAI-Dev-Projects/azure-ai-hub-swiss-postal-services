param appName string
param clientId string
param issuer string
param secretName string
param image string

resource app 'Microsoft.App/containerApps@2026-07-01' existing = {
  name: appName
}
resource auth 'Microsoft.App/containerApps/authConfigs@2026-07-01' existing = {
  parent: app
  name: 'current'
}

var settings = auth.properties
var aad = settings.identityProviders.azureActiveDirectory
var checks = [
  app.properties.template.containers[0].image == image
  settings.platform.enabled
  settings.httpSettings.requireHttps
  settings.globalValidation.unauthenticatedClientAction == 'RedirectToLoginPage'
  empty(settings.globalValidation.?excludedPaths ?? [])
  aad.enabled
  aad.registration.clientId == clientId
  aad.registration.openIdIssuer == issuer
  aad.registration.clientSecretSettingName == secretName
  aad.validation.allowedAudiences == [clientId]
]

output protected bool = empty(filter(checks, ok => !ok))
  ? true
  : fail('Stage and verify authentication before release.')

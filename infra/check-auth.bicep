param appName string
param clientId string
param issuer string
param image string

resource app 'Microsoft.App/containerApps@2026-07-01' existing = {
  name: appName
}
resource auth 'Microsoft.App/containerApps/authConfigs@2026-07-01' existing = {
  parent: app
  name: 'current'
}

func hasSingleSetting(entries array, key string, expected string) bool =>
  map(filter(entries, entry => entry.name == key), entry => entry.?value) == [expected]

var backend = app.properties.template.containers[0]
var settings = auth.properties
var aad = settings.identityProviders.azureActiveDirectory
var checks = [
  backend.image == image
  hasSingleSetting(backend.env, 'AZURE_TENANT_ID', tenant().tenantId)
  hasSingleSetting(backend.env, 'HUB_CLIENT_ID', clientId)
  hasSingleSetting(backend.env, 'HUB_AUTH_MODE', 'container-apps')
  settings.platform.enabled
  settings.httpSettings.requireHttps
  settings.globalValidation.unauthenticatedClientAction == 'RedirectToLoginPage'
  empty(settings.globalValidation.?excludedPaths ?? [])
  aad.enabled
  aad.registration.clientId == clientId
  aad.registration.openIdIssuer == issuer
  empty(aad.registration.?clientSecretSettingName ?? '')
  empty(aad.registration.?clientSecretCertificateThumbprint ?? '')
  empty(aad.registration.?clientSecretCertificateSubjectAlternativeName ?? '')
  empty(app.properties.configuration.?secrets ?? [])
  aad.validation.allowedAudiences == [clientId]
]

output protected bool = empty(filter(checks, ok => !ok))
  ? true
  : fail('Stage and verify authentication before release.')

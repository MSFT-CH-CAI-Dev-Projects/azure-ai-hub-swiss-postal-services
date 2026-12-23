param token string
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

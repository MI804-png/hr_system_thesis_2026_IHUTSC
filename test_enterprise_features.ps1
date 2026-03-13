# Enterprise Foundation Extensions Testing Script
# Tests newly implemented enterprise foundation features

$baseUrl = "http://localhost:8000"
$headers = @{
    "Content-Type" = "application/json"
}

Write-Host "Logging in as admin..." -ForegroundColor Cyan
$loginResponse = Invoke-RestMethod -Uri "$baseUrl/auth/login" `
    -Method Post `
    -Body (@{email="admin@company.com"; password="Admin@123"} | ConvertTo-Json) `
    -Headers $headers

$token = $loginResponse.access_token
$authHeaders = @{
    "Content-Type" = "application/json"
    "Authorization" = "Bearer $token"
}

Write-Host "`n=== TESTING ENTERPRISE FOUNDATION EXTENSIONS ===`n" -ForegroundColor Cyan

$testsPassed = 0
$testsFailed = 0

function Invoke-Test {
    param(
        [string]$Name,
        [scriptblock]$Action
    )
    Write-Host $Name -ForegroundColor Yellow
    try {
        & $Action
        $script:testsPassed++
    } catch {
        $message = $_.Exception.Message
        $responseBody = $null
        if ($_.Exception.Response -and $_.Exception.Response.GetResponseStream()) {
            $reader = New-Object System.IO.StreamReader($_.Exception.Response.GetResponseStream())
            $responseBody = $reader.ReadToEnd()
        }
        Write-Host "   ✗ Failed: $message" -ForegroundColor Red
        if ($responseBody) {
            Write-Host "     Response: $responseBody" -ForegroundColor DarkRed
        }
        $script:testsFailed++
    }
}

$employees = Invoke-RestMethod -Uri "$baseUrl/employees" -Headers $authHeaders
$employeeId = if ($employees.Count -gt 0) { $employees[0].id } else { 1 }
$managerId = if ($employees.Count -gt 1) { $employees[1].id } else { $employeeId }

Invoke-Test "1. Compliance Infrastructure" {
    $rule = @{ country="Hungary"; rule_type="income_tax"; version="2024.2"; effective_from="2024-07-01" }
    $createdRule = Invoke-RestMethod -Uri "$baseUrl/compliance-infrastructure/rules" -Method Post -Body ($rule | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /compliance-infrastructure/rules - $($createdRule.id)" -ForegroundColor Green
    $rules = Invoke-RestMethod -Uri "$baseUrl/compliance-infrastructure/rules" -Headers $authHeaders
    Write-Host "   ✓ GET /compliance-infrastructure/rules - $($rules.Count)" -ForegroundColor Green

    $update = @{ country="Hungary"; title="VAT Update"; effective_date="2024-08-01"; status="published" }
    $createdUpdate = Invoke-RestMethod -Uri "$baseUrl/compliance-infrastructure/updates" -Method Post -Body ($update | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /compliance-infrastructure/updates - $($createdUpdate.id)" -ForegroundColor Green

    $disclaimer = @{ country="Hungary"; text="Compliance guidance is informational."; version="v2"; effective_from="2024-07-01" }
    $createdDisclaimer = Invoke-RestMethod -Uri "$baseUrl/compliance-infrastructure/disclaimers" -Method Post -Body ($disclaimer | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /compliance-infrastructure/disclaimers - $($createdDisclaimer.id)" -ForegroundColor Green
}

Invoke-Test "2. Localization" {
    $setting = @{ country="Hungary"; language_code="hu"; timezone="Europe/Budapest"; currency_code="HUF" }
    $created = Invoke-RestMethod -Uri "$baseUrl/localization/settings" -Method Post -Body ($setting | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /localization/settings - $($created.id)" -ForegroundColor Green
    $list = Invoke-RestMethod -Uri "$baseUrl/localization/settings" -Headers $authHeaders
    Write-Host "   ✓ GET /localization/settings - $($list.Count)" -ForegroundColor Green
}

Invoke-Test "3. Data Governance" {
    $policyJson = '{"country":"EU","data_domain":"employee_records","retention_days":3650,"purge_action":"anonymize"}'
    Write-Host "   payload: $policyJson" -ForegroundColor DarkGray
    $createdPolicy = Invoke-RestMethod -Uri "$baseUrl/data-governance/retention-policies" -Method Post -Body $policyJson -Headers $authHeaders
    Write-Host "   ✓ POST /data-governance/retention-policies - $($createdPolicy.id)" -ForegroundColor Green

    $purgeJson = '{"policy_id":' + $createdPolicy.id + ',"schedule":"monthly"}'
    $createdPurge = Invoke-RestMethod -Uri "$baseUrl/data-governance/purge-rules" -Method Post -Body $purgeJson -Headers $authHeaders
    Write-Host "   ✓ POST /data-governance/purge-rules - $($createdPurge.id)" -ForegroundColor Green

    $jobJson = '{"target_type":"employee","target_id":' + $employeeId + ',"status":"queued"}'
    $createdJob = Invoke-RestMethod -Uri "$baseUrl/data-governance/anonymization-jobs" -Method Post -Body $jobJson -Headers $authHeaders
    Write-Host "   ✓ POST /data-governance/anonymization-jobs - $($createdJob.id)" -ForegroundColor Green

    $tagJson = '{"entity_type":"employee","entity_id":' + $employeeId + ',"classification":"PII","pii_fields":"email"}'
    $createdTag = Invoke-RestMethod -Uri "$baseUrl/data-governance/classification-tags" -Method Post -Body $tagJson -Headers $authHeaders
    Write-Host "   ✓ POST /data-governance/classification-tags - $($createdTag.id)" -ForegroundColor Green

    $logJson = '{"actor":"admin@company.com","action":"view","entity_type":"employee","entity_id":' + $employeeId + '}'
    $createdLog = Invoke-RestMethod -Uri "$baseUrl/data-governance/access-logs" -Method Post -Body $logJson -Headers $authHeaders
    Write-Host "   ✓ POST /data-governance/access-logs - $($createdLog.id)" -ForegroundColor Green
}

Invoke-Test "4. Scalability and Performance" {
    $config = @{ queue_backend="redis"; event_bus="rabbitmq"; cache_backend="redis"; rate_limit_per_tenant=600 }
    $createdConfig = Invoke-RestMethod -Uri "$baseUrl/scalability/configs" -Method Post -Body ($config | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /scalability/configs - $($createdConfig.id)" -ForegroundColor Green

    $rate = @{ name="default"; requests_per_minute=600; burst_limit=120 }
    $createdRate = Invoke-RestMethod -Uri "$baseUrl/scalability/rate-limits" -Method Post -Body ($rate | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /scalability/rate-limits - $($createdRate.id)" -ForegroundColor Green
}

Invoke-Test "5. Security Hardening" {
    $sso = @{ name="Okta"; provider_type="saml"; issuer_url="https://example.okta.com" }
    $createdSso = Invoke-RestMethod -Uri "$baseUrl/security-hardening/sso-providers" -Method Post -Body ($sso | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /security-hardening/sso-providers - $($createdSso.id)" -ForegroundColor Green

    $scim = @{ provider_name="Okta"; base_url="https://example.okta.com/scim"; token="demo" }
    $createdScim = Invoke-RestMethod -Uri "$baseUrl/security-hardening/scim" -Method Post -Body ($scim | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /security-hardening/scim - $($createdScim.id)" -ForegroundColor Green

    $mfa = @{ mode="required"; allowed_methods="totp,sms"; required_for_roles="admin" }
    $createdMfa = Invoke-RestMethod -Uri "$baseUrl/security-hardening/mfa-policies" -Method Post -Body ($mfa | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /security-hardening/mfa-policies - $($createdMfa.id)" -ForegroundColor Green

    $ip = @{ name="HQ"; cidr="192.168.0.0/16"; description="Office" }
    $createdIp = Invoke-RestMethod -Uri "$baseUrl/security-hardening/ip-allowlist" -Method Post -Body ($ip | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /security-hardening/ip-allowlist - $($createdIp.id)" -ForegroundColor Green

    $device = @{ name="Managed Devices"; min_os_version="10.0"; require_managed=$true }
    $createdDevice = Invoke-RestMethod -Uri "$baseUrl/security-hardening/device-trust" -Method Post -Body ($device | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /security-hardening/device-trust - $($createdDevice.id)" -ForegroundColor Green

    $key = @{ key_alias="primary"; algorithm="AES-256" }
    $createdKey = Invoke-RestMethod -Uri "$baseUrl/security-hardening/encryption-keys" -Method Post -Body ($key | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /security-hardening/encryption-keys - $($createdKey.id)" -ForegroundColor Green
}

Invoke-Test "6. Organizational Modeling" {
    $costCenter = @{ code="CC-200"; name="Product" }
    $createdCost = Invoke-RestMethod -Uri "$baseUrl/org-modeling/cost-centers" -Method Post -Body ($costCenter | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /org-modeling/cost-centers - $($createdCost.id)" -ForegroundColor Green

    $unit = @{ name="Product"; region="Global" }
    $createdUnit = Invoke-RestMethod -Uri "$baseUrl/org-modeling/business-units" -Method Post -Body ($unit | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /org-modeling/business-units - $($createdUnit.id)" -ForegroundColor Green

    $entity = @{ name="Default Corp EU"; country="Germany"; registration_number="DE-100" }
    $createdEntity = Invoke-RestMethod -Uri "$baseUrl/org-modeling/legal-entities" -Method Post -Body ($entity | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /org-modeling/legal-entities - $($createdEntity.id)" -ForegroundColor Green

    $matrix = @{ employee_id=$employeeId; manager_id=$managerId; relationship_type="secondary" }
    $createdMatrix = Invoke-RestMethod -Uri "$baseUrl/org-modeling/matrix-links" -Method Post -Body ($matrix | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /org-modeling/matrix-links - $($createdMatrix.id)" -ForegroundColor Green

    $service = @{ name="HR Shared Services"; service_owner="admin@company.com" }
    $createdService = Invoke-RestMethod -Uri "$baseUrl/org-modeling/shared-services" -Method Post -Body ($service | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /org-modeling/shared-services - $($createdService.id)" -ForegroundColor Green
}

Invoke-Test "7. Compensation & Equity" {
    $plan = @{ name="ESOP Plan"; total_shares=1000000; currency="USD" }
    $createdPlan = Invoke-RestMethod -Uri "$baseUrl/compensation/equity-plans" -Method Post -Body ($plan | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /compensation/equity-plans - $($createdPlan.id)" -ForegroundColor Green

    $schedule = @{ name="Standard 4Y"; cliff_months=12; vest_months=48; schedule_type="monthly" }
    $createdSchedule = Invoke-RestMethod -Uri "$baseUrl/compensation/vesting-schedules" -Method Post -Body ($schedule | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /compensation/vesting-schedules - $($createdSchedule.id)" -ForegroundColor Green

    $grant = @{ employee_id=$employeeId; plan_id=$createdPlan.id; shares_granted=5000; vesting_schedule_id=$createdSchedule.id }
    $createdGrant = Invoke-RestMethod -Uri "$baseUrl/compensation/equity-grants" -Method Post -Body ($grant | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /compensation/equity-grants - $($createdGrant.id)" -ForegroundColor Green

    $option = @{ employee_id=$employeeId; grant_price=1.25; shares=2000 }
    $createdOption = Invoke-RestMethod -Uri "$baseUrl/compensation/stock-options" -Method Post -Body ($option | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /compensation/stock-options - $($createdOption.id)" -ForegroundColor Green

    $cap = @{ entity_name="Founders"; ownership_percent=60; shares=600000 }
    $createdCap = Invoke-RestMethod -Uri "$baseUrl/compensation/cap-table" -Method Post -Body ($cap | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /compensation/cap-table - $($createdCap.id)" -ForegroundColor Green

    $ltip = @{ name="Executive LTIP"; metrics="Revenue growth" }
    $createdLtip = Invoke-RestMethod -Uri "$baseUrl/compensation/ltip-plans" -Method Post -Body ($ltip | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /compensation/ltip-plans - $($createdLtip.id)" -ForegroundColor Green
}

Invoke-Test "8. Workforce Planning" {
    $forecastJson = '{"department":"Engineering","period":"2024-Q4","budgeted_headcount":50,"actual_headcount":45,"variance":-5}'
    Write-Host "   forecast payload: $forecastJson" -ForegroundColor DarkGray
    $createdForecast = Invoke-RestMethod -Uri "$baseUrl/workforce-planning/headcount-forecasts" -Method Post -Body $forecastJson -Headers $authHeaders
    Write-Host "   ✓ POST /workforce-planning/headcount-forecasts - $($createdForecast.id)" -ForegroundColor Green

    $scenarioJson = '{"name":"Hiring Push","description":"Add 10 engineers","assumptions":"10 hires in Q2"}'
    Write-Host "   scenario payload: $scenarioJson" -ForegroundColor DarkGray
    $createdScenario = Invoke-RestMethod -Uri "$baseUrl/workforce-planning/scenarios" -Method Post -Body $scenarioJson -Headers $authHeaders
    Write-Host "   ✓ POST /workforce-planning/scenarios - $($createdScenario.id)" -ForegroundColor Green

    $costJson = '{"scenario_id":' + $createdScenario.id + ',"department":"Engineering","total_cost":1200000,"currency":"USD"}'
    $createdCost = Invoke-RestMethod -Uri "$baseUrl/workforce-planning/cost-simulations" -Method Post -Body $costJson -Headers $authHeaders
    Write-Host "   ✓ POST /workforce-planning/cost-simulations - $($createdCost.id)" -ForegroundColor Green

    $budgetJson = '{"department":"Engineering","period":"2024","budget_amount":2000000,"actual_amount":1850000,"variance":-150000,"currency":"USD"}'
    $createdBudget = Invoke-RestMethod -Uri "$baseUrl/workforce-planning/department-budgets" -Method Post -Body $budgetJson -Headers $authHeaders
    Write-Host "   ✓ POST /workforce-planning/department-budgets - $($createdBudget.id)" -ForegroundColor Green
}

Invoke-Test "9. Document Templates" {
    $template = @{ name="Offer Letter"; doc_type="offer_letter"; country="USA"; version="v1"; content="Hello {{employee_name}}" }
    $createdTemplate = Invoke-RestMethod -Uri "$baseUrl/document-templates/templates" -Method Post -Body ($template | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /document-templates/templates - $($createdTemplate.id)" -ForegroundColor Green

    $variable = @{ template_id=$createdTemplate.id; name="employee_name"; description="Employee full name" }
    $createdVariable = Invoke-RestMethod -Uri "$baseUrl/document-templates/variables" -Method Post -Body ($variable | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /document-templates/variables - $($createdVariable.id)" -ForegroundColor Green

    $request = @{ template_id=$createdTemplate.id; payload='{ "employee_name": "Evan Employee" }' }
    $createdRequest = Invoke-RestMethod -Uri "$baseUrl/document-templates/generation-requests" -Method Post -Body ($request | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /document-templates/generation-requests - $($createdRequest.id)" -ForegroundColor Green
}

Invoke-Test "10. Marketplace and Ecosystem" {
    $plugin = @{ name="Time Tracker"; category="productivity"; version="1.0"; provider="Acme" }
    $createdPlugin = Invoke-RestMethod -Uri "$baseUrl/marketplace/plugins" -Method Post -Body ($plugin | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /marketplace/plugins - $($createdPlugin.id)" -ForegroundColor Green

    $app = @{ name="Acme Integrations"; owner_email="dev@acme.com" }
    $createdApp = Invoke-RestMethod -Uri "$baseUrl/marketplace/developer-apps" -Method Post -Body ($app | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /marketplace/developer-apps - $($createdApp.id)" -ForegroundColor Green

    $webhook = @{ event_type="employee.created"; target_url="https://example.com/webhook"; secret="demo" }
    $createdWebhook = Invoke-RestMethod -Uri "$baseUrl/marketplace/webhooks" -Method Post -Body ($webhook | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /marketplace/webhooks - $($createdWebhook.id)" -ForegroundColor Green

    $policy = @{ name="default"; requests_per_minute=600; burst_limit=120 }
    $createdPolicy = Invoke-RestMethod -Uri "$baseUrl/marketplace/rate-policies" -Method Post -Body ($policy | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /marketplace/rate-policies - $($createdPolicy.id)" -ForegroundColor Green
}

Write-Host "`n=== TEST SUMMARY ===" -ForegroundColor Cyan
Write-Host "Tests Passed: $testsPassed" -ForegroundColor Green
Write-Host "Tests Failed: $testsFailed" -ForegroundColor $(if ($testsFailed -eq 0) {"Green"} else {"Red"})
Write-Host "Total Tests: $($testsPassed + $testsFailed)" -ForegroundColor Cyan

if ($testsFailed -eq 0) {
    Write-Host "`n✓ ALL ENTERPRISE FOUNDATION EXTENSIONS WORKING!" -ForegroundColor Green
} else {
    Write-Host "`n✗ Some features need attention" -ForegroundColor Yellow
}

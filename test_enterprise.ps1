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
}

Invoke-Test "2. Localization" {
    $setting = @{ country="Hungary"; language_code="hu"; timezone="Europe/Budapest"; currency_code="HUF" }
    $created = Invoke-RestMethod -Uri "$baseUrl/localization/settings" -Method Post -Body ($setting | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /localization/settings - $($created.id)" -ForegroundColor Green
}

Invoke-Test "3. Data Governance" {
    $policyJson = '{"country":"EU","data_domain":"employee_records","retention_days":3650,"purge_action":"anonymize"}'
    Write-Host "   payload: $policyJson" -ForegroundColor DarkGray
    $createdPolicy = Invoke-RestMethod -Uri "$baseUrl/data-governance/retention-policies" -Method Post -Body $policyJson -Headers $authHeaders
    Write-Host "   ✓ POST /data-governance/retention-policies - $($createdPolicy.id)" -ForegroundColor Green

    $purgeJson = '{"policy_id":' + $createdPolicy.id + ',"schedule":"monthly"}'
    $createdPurge = Invoke-RestMethod -Uri "$baseUrl/data-governance/purge-rules" -Method Post -Body $purgeJson -Headers $authHeaders
    Write-Host "   ✓ POST /data-governance/purge-rules - $($createdPurge.id)" -ForegroundColor Green
}

Invoke-Test "4. Scalability and Performance" {
    $config = @{ queue_backend="redis"; event_bus="rabbitmq"; cache_backend="redis"; rate_limit_per_tenant=600 }
    $createdConfig = Invoke-RestMethod -Uri "$baseUrl/scalability/configs" -Method Post -Body ($config | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /scalability/configs - $($createdConfig.id)" -ForegroundColor Green
}

Invoke-Test "5. Security Hardening" {
    $sso = @{ name="Okta"; provider_type="saml"; issuer_url="https://example.okta.com" }
    $createdSso = Invoke-RestMethod -Uri "$baseUrl/security-hardening/sso-providers" -Method Post -Body ($sso | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /security-hardening/sso-providers - $($createdSso.id)" -ForegroundColor Green
}

Invoke-Test "6. Organizational Modeling" {
    $costCenter = @{ code="CC-200"; name="Product" }
    $createdCost = Invoke-RestMethod -Uri "$baseUrl/org-modeling/cost-centers" -Method Post -Body ($costCenter | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /org-modeling/cost-centers - $($createdCost.id)" -ForegroundColor Green
}

Invoke-Test "7. Compensation & Equity" {
    $plan = @{ name="ESOP Plan"; total_shares=1000000; currency="USD" }
    $createdPlan = Invoke-RestMethod -Uri "$baseUrl/compensation/equity-plans" -Method Post -Body ($plan | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /compensation/equity-plans - $($createdPlan.id)" -ForegroundColor Green
}

Invoke-Test "8. Workforce Planning" {
    $forecast = @{ department="Engineering"; period="2024-Q4"; budgeted_headcount=50; actual_headcount=45; variance=-5 }
    $createdForecast = Invoke-RestMethod -Uri "$baseUrl/workforce-planning/headcount-forecasts" -Method Post -Body ($forecast | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /workforce-planning/headcount-forecasts - $($createdForecast.id)" -ForegroundColor Green
}

Invoke-Test "9. Document Templates" {
    $template = @{ name="Offer Letter"; doc_type="offer_letter"; country="USA"; version="v1"; content="Hello {{employee_name}}" }
    $createdTemplate = Invoke-RestMethod -Uri "$baseUrl/document-templates/templates" -Method Post -Body ($template | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /document-templates/templates - $($createdTemplate.id)" -ForegroundColor Green
}

Invoke-Test "10. Marketplace and Ecosystem" {
    $plugin = @{ name="Time Tracker"; category="productivity"; version="1.0"; provider="Acme" }
    $createdPlugin = Invoke-RestMethod -Uri "$baseUrl/marketplace/plugins" -Method Post -Body ($plugin | ConvertTo-Json -Depth 5) -Headers $authHeaders
    Write-Host "   ✓ POST /marketplace/plugins - $($createdPlugin.id)" -ForegroundColor Green
}

Write-Host "`n=== TEST SUMMARY ===" -ForegroundColor Cyan
Write-Host "Tests Passed: $testsPassed" -ForegroundColor Green
Write-Host "Tests Failed: $testsFailed" -ForegroundColor $(if ($testsFailed -eq 0) {"Green"} else {"Red"})
Write-Host "Total Tests: $($testsPassed + $testsFailed)" -ForegroundColor Cyan

if ($testsFailed -eq 0) {
    Write-Host "`nAll enterprise foundation extensions working!" -ForegroundColor Green
} else {
    Write-Host "`nSome features need attention" -ForegroundColor Yellow
}

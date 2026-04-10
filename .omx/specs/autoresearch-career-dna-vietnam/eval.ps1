$report = ".omx\specs\autoresearch-career-dna-vietnam\outputs\final-report.md"

$required = @(
  "Psychometric Assessment Feasibility",
  "Career Matching Formula",
  "Vietnam Occupation Taxonomy / Crosswalk",
  "Market Evidence Strategy",
  "CV Parsing Strategy",
  "Vietnamese NLP Stack",
  "Spring-Agent Tool Boundaries",
  "Deterministic vs Agentic Boundary",
  "Production-ready vs Research-only",
  "Recommendations",
  "Open Risks",
  "Sources"
)

if (!(Test-Path $report)) {
  @{ pass = $false; score = 0; reason = "missing final report"; report = $report } | ConvertTo-Json -Compress
  exit 0
}

$text = Get-Content -Raw $report
$missing = @($required | Where-Object { $text -notmatch [regex]::Escape($_) })

if ($text -match "free-form LLM psychometric scoring as MVP truth") {
  @{ pass = $false; score = 0.1; reason = "invalid conclusion: free-form psychometric scoring promoted to MVP truth" } | ConvertTo-Json -Compress
  exit 0
}

if ($text -match "CV parsing is required in launch MVP") {
  @{ pass = $false; score = 0.1; reason = "invalid conclusion: CV parsing promoted back into launch MVP" } | ConvertTo-Json -Compress
  exit 0
}

$covered = $required.Count - $missing.Count
$score = [math]::Round(($covered / $required.Count), 4)

if ($missing.Count -gt 0) {
  @{ pass = $false; score = $score; missing = $missing } | ConvertTo-Json -Compress
  exit 0
}

@{ pass = $true; score = 1; missing = @() } | ConvertTo-Json -Compress

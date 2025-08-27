<#
tasks.ps1 for boilfast
Usage:
  pwsh -File tasks.ps1 <setup|precommit|lint|ruff|format|typecheck|
                        security|test|coverage|ci|clean|dev>
#>

param(
  [ValidateSet('setup','precommit','lint','ruff','format','typecheck',
               'security','test','coverage','ci','clean','dev')]
  [string]$Task = 'ci'
)

function Run($args) {
  $cmd = "poetry run $args"
  Write-Host ">> $cmd" -ForegroundColor Cyan
  pwsh -NoProfile -Command $cmd
  if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

function Set-TestEnv {
  $env:DEBUG = "true"
  $env:JWT_SECRET = "test-secret"
  $env:EMAIL_ENABLED = "false"
  $env:RATE_LIMIT_ENABLED = "false"
  $env:CACHE_ENABLED = "false"
  $env:TRUSTED_HOSTS = "localhost,127.0.0.1,testserver"
}

switch ($Task) {
  'setup'     { Run "poetry install" }
  'precommit' { Run "pre-commit install" }
  'ruff'      { Run "ruff check . --fix" }
  'format'    { Run "ruff format ." }
  'typecheck' { Run "mypy src" }
  'security'  { Run "bandit -c bandit.yml -q -r src" }
  'lint'      {
    Run "ruff check . --fix"
    Run "mypy src"
    Run "bandit -c bandit.yml -q -r src"
  }
  'test'      {
    Set-TestEnv
    Run "pytest -q -v --maxfail=1 --disable-warnings"
  }
  'coverage'  {
    Set-TestEnv
    Run "pytest -q -v --cov=src --cov-report=term --cov-report=xml"
  }
  'ci'        {
    Run "ruff format ."
    Run "ruff check . --fix"
    Run "mypy src"
    Run "bandit -c bandit.yml -q -r src"
    Set-TestEnv
    Run "pytest -q -v --maxfail=1 --disable-warnings --cov=src `
         --cov-report=term --cov-report=xml"
  }
  'clean'     {
    Remove-Item -Recurse -Force -ErrorAction SilentlyContinue `
      .pytest_cache, .mypy_cache, .ruff_cache, htmlcov, `
      coverage.xml, .coverage
    Get-ChildItem -Recurse -Directory -Filter "__pycache__" `
      | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
  }
  'dev'       { Run "uvicorn boilfast.main:app --reload --port 8000" }
}

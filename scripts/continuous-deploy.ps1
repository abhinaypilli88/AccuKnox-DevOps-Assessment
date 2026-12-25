param(
    [ValidateRange(60, 3600)]
    [int]$PollInterval = 60,
    [switch]$Once
)

$ErrorActionPreference = "Stop"

$Repository = "abhinaypilli88/AccuKnox-DevOps-Assessment"
$ImageName = "ghcr.io/abhinaypilli88/accuknox-devops-assessment"
$Deployment = "wisecow-deployment"
$Container = "wisecow"
$Context = "minikube"
$Namespace = "default"

$ApiUrl = "https://api.github.com/repos/$Repository/actions/workflows/ci-cd.yaml/runs?branch=main&event=push&status=success&per_page=1"

function Write-Log {
    param(
        [string]$Message,
        [string]$Level = "INFO"
    )

    $Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    Write-Host "[$Timestamp] [$Level] $Message"
}

function Invoke-Kube {
    & kubectl --context $Context -n $Namespace @args

    if ($LASTEXITCODE -ne 0) {
        throw "kubectl command failed."
    }
}

function Update-Wisecow {

    Write-Log "Checking GitHub for successful CI/CD runs..."

    $Response = Invoke-RestMethod `
        -Uri $ApiUrl `
        -Headers @{
            "Accept" = "application/vnd.github+json"
            "User-Agent" = "Wisecow-CD"
        } `
        -TimeoutSec 30

    if (-not $Response.workflow_runs) {
        Write-Log "No successful workflow found." "WARN"
        return
    }

    $Run = $Response.workflow_runs[0]
    $CommitSha = $Run.head_sha

    if ($CommitSha -notmatch '^[a-f0-9]{40}$') {
        throw "Invalid commit SHA received."
    }

    if ($Run.head_branch -ne "main" -or
        $Run.conclusion -ne "success" -or
        $Run.event -ne "push" -or
        $Run.head_repository.full_name -ne $Repository) {
        throw "Workflow is not a trusted successful main branch push."
    }

    $TargetImage = "${ImageName}:${CommitSha}"

    $DeploymentJson = Invoke-Kube get deployment $Deployment -o json

    $DeploymentData = ($DeploymentJson -join "`n") |
        ConvertFrom-Json

    $ContainerData = $DeploymentData.spec.template.spec.containers |
        Where-Object { $_.name -eq $Container }

    if (-not $ContainerData) {
        throw "Wisecow container not found."
    }

    $CurrentImage = $ContainerData.image

    Write-Log "Current image: $CurrentImage"
    Write-Log "Target image:  $TargetImage"

    if ($CurrentImage -eq $TargetImage) {

        Invoke-Kube rollout status "deployment/$Deployment" `
            --timeout=300s

        Write-Log "Application is already up to date."
        return
    }

    Write-Log "New successful version detected."

    Invoke-Kube set image "deployment/$Deployment" `
        "$Container=$TargetImage"

    try {
        Invoke-Kube rollout status "deployment/$Deployment" `
            --timeout=300s

        Write-Log "Deployment completed successfully." "SUCCESS"

        Invoke-Kube get pods -l app=wisecow
    }
    catch {
        Write-Log "Deployment failed. Restoring previous image." "ERROR"

        Invoke-Kube set image "deployment/$Deployment" `
            "$Container=$CurrentImage"

        Invoke-Kube rollout status "deployment/$Deployment" `
            --timeout=300s

        throw "Deployment failed and previous image was restored."
    }
}

Write-Log "Wisecow Continuous Deployment started."
Write-Log "Repository: $Repository"
Write-Log "Kubernetes context: $Context"
Write-Log "Polling interval: $PollInterval seconds"

do {
    try {
        Update-Wisecow
    }
    catch {
        Write-Log $_.Exception.Message "ERROR"

        if ($Once) {
            exit 1
        }
    }

    if (-not $Once) {
        Write-Log "Waiting $PollInterval seconds..."
        Start-Sleep -Seconds $PollInterval
    }

} while (-not $Once)

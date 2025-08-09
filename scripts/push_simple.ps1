# GitHub One-Click Push Script
# Usage: Just modify the GitHub token and repository URL below, then run the script

# ===========Configuration Area (Only need to modify these two items)===========
$repoName = "jdhu2025/trading-agents-crypto" # Replace with your repository name, format: username/reponame
# =============================================

# Prompt user to input GitHub token
$token = Read-Host -Prompt "Please enter your GitHub access token" -AsSecureString
$BSTR = [System.Runtime.InteropServices.Marshal]::SecureStringToBSTR($token)
$token = [System.Runtime.InteropServices.Marshal]::PtrToStringAuto($BSTR)
[System.Runtime.InteropServices.Marshal]::ZeroFreeBSTR($BSTR)

# Build complete URL
$repoUrl = "https://${token}@github.com/${repoName}.git"

# Set error handling
$ErrorActionPreference = "Stop"
$retryCount = 3

# Log function
function Write-Log {
    param(
        [string]$message,
        [string]$color = "White"
    )
    Write-Host "[$(Get-Date -Format 'HH:mm:ss')] $message" -ForegroundColor $color
}

# Display welcome message
Clear-Host
Write-Log "===== GitHub One-Click Push Script =====" "Cyan"
Write-Log "Preparing to push code to repository: $repoName" "Cyan"
Write-Log "Note: This operation may overwrite changes in the remote repository!" "Yellow"

try {
    # 1. Check if Git is installed
    Write-Log "Checking if Git is installed..." "Gray"
    if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
        Write-Log "Error: Git is not installed. Please install Git first." "Red"
        exit 1
    }
    
    # Clean Git history to remove sensitive information
$cleanHistory = Read-Host "Clean Git history to remove sensitive information? This will create a new Git repository (y/N)"
    if ($cleanHistory -eq "y" -or $cleanHistory -eq "Y") {
        Write-Log "Cleaning Git history..." "Yellow"
        
        # Backup current files
        Write-Log "Backing up current files..." "Gray"
        $tempDir = "temp_backup_$(Get-Date -Format 'yyyyMMddHHmmss')"
        New-Item -ItemType Directory -Path $tempDir -Force | Out-Null
        
        # Copy all non-.git files to temp directory
        Get-ChildItem -Path "." -Exclude ".git", $tempDir | 
            ForEach-Object {
                $targetPath = Join-Path -Path $tempDir -ChildPath $_.FullName.Substring((Get-Location).Path.Length + 1)
                if ($_.PSIsContainer) {
                    New-Item -ItemType Directory -Path $targetPath -Force | Out-Null
                } else {
                    Copy-Item -Path $_.FullName -Destination $targetPath -Force
                }
            }
        
        # Delete existing .git directory
        if (Test-Path ".git") {
            Write-Log "Deleting existing Git repository..." "Gray"
            Remove-Item -Path ".git" -Recurse -Force
        }
        
        # Reinitialize Git repository
        Write-Log "Reinitializing Git repository..." "Gray"
        git init
        if ($LASTEXITCODE -ne 0) { throw "Git initialization failed" }
        
        # Restore files from backup
        Write-Log "Restoring files..." "Gray"
        Get-ChildItem -Path $tempDir | 
            ForEach-Object {
                if ($_.PSIsContainer) {
                    $dirName = $_.Name
                    if ($dirName -ne ".git") {
                        Copy-Item -Path $_.FullName -Destination "." -Recurse -Force
                    }
                } else {
                    Copy-Item -Path $_.FullName -Destination "." -Force
                }
            }
        
        # Delete temp directory
        Write-Log "Cleaning up temp files..." "Gray"
        Remove-Item -Path $tempDir -Recurse -Force
        
        Write-Log "Git history has been cleaned" "Green"
    }
    
    # 2. Generate standard .gitignore
    Write-Log "Generating .gitignore file..." "Gray"
    $gitignoreContent = @"
node_modules/
.next/
dist/
build/
.env
.env.local
.DS_Store
*.log
npm-debug.log*
yarn-debug.log*
yarn-error.log*
"@
    Set-Content -Path ".gitignore" -Value $gitignoreContent -Force
    Write-Log "Generated .gitignore file" "Green"

    # 3. Check if Git is already initialized
    if (-not (Test-Path ".git")) {
        Write-Log "Initializing Git repository..." "Gray"
        git init
        if ($LASTEXITCODE -ne 0) { throw "Git initialization failed" }
        Write-Log "Git repository initialized successfully" "Green"
    } else {
        Write-Log "Detected existing Git repository" "Gray"
    }

    # 4. Configure Git user (if not configured)
    $userName = git config --get user.name
    $userEmail = git config --get user.email
    
    if (-not $userName -or -not $userEmail) {
        Write-Log "Configuring Git user information..." "Gray"
        git config --local user.name "GitHub User"
        git config --local user.email "user@example.com"
        Write-Log "Git user information configured" "Green"
    }

    # 5. Add remote repository
    Write-Log "Configuring remote repository..." "Gray"
    
    # Check if origin already exists
    $originExists = git remote | Where-Object { $_ -eq "origin" }
    if ($originExists) {
        git remote set-url origin $repoUrl
    } else {
        git remote add origin $repoUrl
    }
    
    if ($LASTEXITCODE -ne 0) { throw "Remote repository configuration failed" }
    Write-Log "Remote repository configured successfully" "Green"

    # 6. Add all files
    Write-Log "Adding files to staging area..." "Gray"
    git add .
    if ($LASTEXITCODE -ne 0) { throw "Failed to add files" }
    Write-Log "All files added to staging area" "Green"

    # 7. Commit changes
    Write-Log "Committing changes..." "Gray"
    $commitMsg = "update: Code update - $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
    git commit -m $commitMsg
    
    # If there are no changes, it might fail, but this is not an error
    if ($LASTEXITCODE -ne 0) {
        # Check if it's because there are no changes
        $status = git status -s
        if (-not $status) {
            Write-Log "No file changes detected, continuing with push..." "Yellow"
        } else {
            throw "Failed to commit changes"
        }
    } else {
        Write-Log "Changes committed" "Green"
    }

    # 8. Switch to main branch
    Write-Log "Switching to main branch..." "Gray"
    git branch -M main
    if ($LASTEXITCODE -ne 0) { throw "Failed to switch branch" }
    Write-Log "Switched to main branch" "Green"

    # 9. Push to remote repository (with retry logic)
    $pushSuccess = $false
    $attempt = 0
    
    while (-not $pushSuccess -and $attempt -lt $retryCount) {
        $attempt++
        Write-Log "Pushing to GitHub (attempt $attempt/$retryCount)..." "Yellow"
        
        # If history was cleaned, use force push
        if ($cleanHistory -eq "y" -or $cleanHistory -eq "Y") {
            git push -f -u origin main
        } else {
            git push -u origin main
        }
        
        if ($LASTEXITCODE -eq 0) {
            $pushSuccess = $true
            Write-Log "Successfully pushed to GitHub!" "Green"
        } else {
            if ($attempt -lt $retryCount) {
                Write-Log "Push failed, trying force push..." "Yellow"
                
                # Ask if force push should be attempted
                $forcePush = Read-Host "Push failed. Try force push (y/N)? Force push will overwrite remote changes"
                
                if ($forcePush -eq "y" -or $forcePush -eq "Y") {
                    git push -f origin main
                    
                    if ($LASTEXITCODE -eq 0) {
                        $pushSuccess = $true
                        Write-Log "Force push successful!" "Green"
                    } else {
                        Write-Log "Force push failed, trying other methods..." "Red"
                    }
                } else {
                    Write-Log "User canceled force push" "Yellow"
                }
            }
        }
        
        # If push failed and maximum attempts reached, try checking token
        if (-not $pushSuccess -and $attempt -eq $retryCount) {
            Write-Log "All push attempts failed. Might be a token issue." "Red"
            
            # Try pushing via HTTPS
            Write-Log "Trying browser authentication..." "Yellow"
            $repoUrlNoToken = "https://github.com/${repoName}.git"
            git remote set-url origin $repoUrlNoToken
            git push -u origin main
            
            if ($LASTEXITCODE -eq 0) {
                $pushSuccess = $true
                Write-Log "Successfully pushed via browser authentication!" "Green"
            } else {
                Write-Log "All push methods failed" "Red"
                throw "Unable to push to GitHub"
            }
        }
    }

    # 10. Final success message
    if ($pushSuccess) {
        Write-Log "===============================================" "Green"
        Write-Log "✅ Code successfully pushed to GitHub!" "Green"
        Write-Log "Repository: https://github.com/$repoName" "Cyan"
        Write-Log "If using Vercel, go to Vercel console to trigger redeployment: https://vercel.com/dashboard" "Yellow"
        Write-Log "===============================================" "Green"
    }
} catch {
    Write-Log "Error: $_" "Red"
    Write-Log "Operation failed. Please check the error message." "Red"
    
    # Provide troubleshooting tips
    Write-Log "Troubleshooting tips:" "Yellow"
    Write-Log "1. Make sure GitHub token is valid and has 'repo' permissions" "Yellow"
    Write-Log "2. Check if repository name is correct" "Yellow"
    Write-Log "3. Ensure network connection is working" "Yellow"
    Write-Log "4. If repository doesn't exist, create it on GitHub first" "Yellow"
    
    exit 1
} 
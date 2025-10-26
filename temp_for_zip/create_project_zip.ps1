# Create a timestamp for the zip file name
$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$zipName = "gan_project_$timestamp.zip"

# Create a temporary directory
$tempDir = ".\temp_for_zip"
New-Item -ItemType Directory -Path $tempDir -Force

# Copy files to temporary directory, excluding unnecessary ones
$excludeList = @(
    '*.pyc',
    '__pycache__',
    'myenv',
    'venv',
    'ENV',
    '.git',
    '.vscode',
    '.idea',
    '*.zip',
    'temp_for_zip'
)

Get-ChildItem -Path . -Exclude $excludeList |
    Copy-Item -Destination $tempDir -Recurse -Force

# Create the zip file
Compress-Archive -Path "$tempDir\*" -DestinationPath $zipName -Force

# Clean up temporary directory
Remove-Item -Path $tempDir -Recurse -Force

Write-Host "Project has been zipped to: $zipName"
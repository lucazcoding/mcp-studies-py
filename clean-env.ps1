# Limpa secrets de todos os .env do projeto
Write-Host "Starting env cleanup..." -ForegroundColor Green

$files = Get-ChildItem -Path . -Recurse -Include *.env*,*.env.example

foreach ($file in $files) {

    Write-Host "Cleaning: $($file.FullName)" -ForegroundColor Yellow

    $content = Get-Content $file.FullName

    $cleaned = foreach ($line in $content) {

        # ignora comentários e linhas vazias
        if ($line -match "^\s*#" -or $line.Trim() -eq "") {
            $line
        }
        elseif ($line -match "^\s*[A-Za-z0-9_]+\s*=") {
            $var = $line.Split("=")[0].Trim()
            "$var=your_value_here"
        }
        else {
            $line
        }
    }

    $cleaned | Set-Content $file.FullName
}

Write-Host "DONE: all env files cleaned." -ForegroundColor Green
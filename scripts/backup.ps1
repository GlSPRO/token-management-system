Param(
    [string]$OutFile = "backup.dump",
    [string]$DbHost = $env:DATABASE_HOST -or 'localhost',
    [string]$DbUser = $env:DATABASE_USER -or 'postgres',
    [string]$DbName = $env:DATABASE_NAME -or 'tokensdb'
)

Write-Host "Creating backup $OutFile from $DbHost/$DbName as $DbUser"
$env:PGPASSWORD = $env:DATABASE_PASSWORD
& pg_dump -h $DbHost -U $DbUser -F c -b -v -f $OutFile $DbName

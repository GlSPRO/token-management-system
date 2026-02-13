Param(
    [string]$InFile = "backup.dump",
    [string]$DbHost = $env:DATABASE_HOST -or 'localhost',
    [string]$DbUser = $env:DATABASE_USER -or 'postgres',
    [string]$DbName = $env:DATABASE_NAME -or 'tokensdb'
)

Write-Host "Restoring $InFile to $DbHost/$DbName as $DbUser"
$env:PGPASSWORD = $env:DATABASE_PASSWORD
# create DB if not exists
& psql -h $DbHost -U $DbUser -c "CREATE DATABASE $DbName;" 2>$null
& pg_restore -h $DbHost -U $DbUser -d $DbName -v $InFile

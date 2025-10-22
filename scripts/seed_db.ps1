# Seed Database with Sample Data

Write-Host "Seeding database..." -ForegroundColor Yellow

$DATA_FILE = "ingestion\sample_data\schemes_sample.json"

# Check if MongoDB is running
try {
    mongosh --eval "db.version()" --quiet
} catch {
    Write-Host "ERROR: MongoDB is not running" -ForegroundColor Red
    Write-Host "Start MongoDB with: mongod" -ForegroundColor Yellow
    exit 1
}

# Import data
Write-Host "Importing schemes..." -ForegroundColor Yellow
mongoimport --db sarkaar-saathi --collection schemes --file $DATA_FILE --jsonArray --drop

Write-Host "Database seeded successfully!" -ForegroundColor Green

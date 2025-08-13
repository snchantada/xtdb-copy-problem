# XTDB Copy Problem Reproduction

This is a minimal reproduction case for an issue with XTDB's `COPY` command and the `xt/id` field.

## Problem Description

When using `COPY FROM STDIN WITH (FORMAT = 'transit-json')` in Python:

1. Including both `xt/id` and `_id` allows successful insertion
2. But `SELECT * FROM table` fails with: `Field table.1/xt/id not found in relation`
3. Using only `_id` may fail during insertion

## Setup

1. **Start XTDB and Kafka:**
   ```bash
   docker-compose up -d
   ```

2. **Wait for services to be ready:**
   ```bash
   # Check if XTDB is responding
   curl http://localhost:9090/status
   
   # Or check logs
   docker logs xtdb
   ```

3. **Install dependencies:**
   ```bash
   pip install psycopg2-binary
   
   # Make sure jq is installed
   brew install jq  # macOS
   # or
   apt-get install jq  # Ubuntu
   ```

## Reproduction Steps

### Automated Test

Run the reproduction script:
```bash
python ingest_repro.py
```

This script will:
1. Test COPY with both `xt/id` and `_id`
2. Test COPY with only `_id`
3. Show which approach works for insertion vs. querying

### Manual Test

1. **Test with both xt/id and _id:**
   ```bash
   psql -h localhost -p 5432 -U xtdb -d xtdb -c "\\copy test_items from PROGRAM 'jq -rc \".\" sample_data.json' WITH (FORMAT = 'transit-json');"
   
   # This should succeed
   
   # But this may fail:
   psql -h localhost -p 5432 -U xtdb -d xtdb -c "SELECT * FROM test_items;"
   ```

2. **Test with only _id:**
   ```bash
   psql -h localhost -p 5432 -U xtdb -d xtdb -c "\\copy test_items_only_id from PROGRAM 'jq -rc \".\" sample_data_only_id.json' WITH (FORMAT = 'transit-json');"
   ```

## Expected Behavior

According to XTDB team, when using Python (string keys), we should:
- Use only `_id` field
- Not include `xt/id` field
- Both insertion and querying should work

## Environment

- **Language:** Python 3.x
- **Database:** XTDB v2 (latest)
- **Interface:** PostgreSQL driver (psycopg2)
- **Format:** transit-json
- **Key Type:** String keys (not Clojure keywords)

## Files

- `docker-compose.yml` - XTDB + Kafka setup
- `xtdb-config/xtdb.edn` - XTDB configuration
- `ingest_repro.py` - Automated reproduction script
- `sample_data.json` - Test data with both `xt/id` and `_id`
- `sample_data_only_id.json` - Test data with only `_id`

## Cleanup

```bash
# Stop services
docker-compose down

# Remove volumes (optional)
docker-compose down -v
```

#!/usr/bin/env python3
"""
Minimal reproduction script for XTDB COPY issue with xt/id field
Demonstrates the problem where COPY requires xt/id but SELECT * fails to read it
"""

import psycopg2
import json
import tempfile
import subprocess
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def connect_to_xtdb():
    """Connect to XTDB via PostgreSQL"""
    try:
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            dbname="xtdb",
            user="xtdb"
        )
        logger.info("✅ Connected to XTDB")
        return conn
    except Exception as e:
        logger.error(f"❌ Connection failed: {e}")
        return None

def test_with_xt_id():
    """Test ingestion with both xt/id and _id"""
    logger.info("🧪 Testing with both xt/id and _id...")
    
    # Sample data with both xt/id and _id
    test_data = [
        {
            "xt/id": "item-1",
            "_id": "item-1",
            "title": "Test Item 1",
            "price": 99.99
        },
        {
            "xt/id": "item-2", 
            "_id": "item-2",
            "title": "Test Item 2",
            "price": 149.99
        }
    ]
    
    # Create temporary file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as tmp_file:
        for record in test_data:
            json.dump(record, tmp_file)
            tmp_file.write('\n')
        tmp_file_path = tmp_file.name
    
    try:
        # Execute COPY command
        copy_command = f"\\copy test_items from PROGRAM 'jq -rc \".\" {tmp_file_path}' WITH (FORMAT = 'transit-json');"
        
        logger.info("🔄 Executing COPY command with xt/id and _id...")
        result = subprocess.run([
            'psql', '-h', 'localhost', '-p', '5432', '-U', 'xtdb', '-d', 'xtdb',
            '-c', copy_command
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            logger.info(f"✅ COPY succeeded: {result.stdout}")
            
            # Now try to SELECT * from the table
            logger.info("🔍 Trying SELECT * from test_items...")
            select_result = subprocess.run([
                'psql', '-h', 'localhost', '-p', '5432', '-U', 'xtdb', '-d', 'xtdb',
                '-c', 'SELECT * FROM test_items;'
            ], capture_output=True, text=True)
            
            if select_result.returncode == 0:
                logger.info(f"✅ SELECT * succeeded: {select_result.stdout}")
            else:
                logger.error(f"❌ SELECT * failed: {select_result.stderr}")
                
        else:
            logger.error(f"❌ COPY failed: {result.stderr}")
            
    except Exception as e:
        logger.error(f"❌ Error during test: {e}")
    finally:
        import os
        os.unlink(tmp_file_path)

def test_with_only_id():
    """Test ingestion with only _id"""
    logger.info("🧪 Testing with only _id...")
    
    # Sample data with only _id
    test_data = [
        {
            "_id": "item-3",
            "title": "Test Item 3",
            "price": 199.99
        },
        {
            "_id": "item-4",
            "title": "Test Item 4", 
            "price": 249.99
        }
    ]
    
    # Create temporary file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as tmp_file:
        for record in test_data:
            json.dump(record, tmp_file)
            tmp_file.write('\n')
        tmp_file_path = tmp_file.name
    
    try:
        # Execute COPY command
        copy_command = f"\\copy test_items_only_id from PROGRAM 'jq -rc \".\" {tmp_file_path}' WITH (FORMAT = 'transit-json');"
        
        logger.info("🔄 Executing COPY command with only _id...")
        result = subprocess.run([
            'psql', '-h', 'localhost', '-p', '5432', '-U', 'xtdb', '-d', 'xtdb',
            '-c', copy_command
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            logger.info(f"✅ COPY succeeded: {result.stdout}")
            
            # Now try to SELECT * from the table
            logger.info("🔍 Trying SELECT * from test_items_only_id...")
            select_result = subprocess.run([
                'psql', '-h', 'localhost', '-p', '5432', '-U', 'xtdb', '-d', 'xtdb',
                '-c', 'SELECT * FROM test_items_only_id;'
            ], capture_output=True, text=True)
            
            if select_result.returncode == 0:
                logger.info(f"✅ SELECT * succeeded: {select_result.stdout}")
            else:
                logger.error(f"❌ SELECT * failed: {select_result.stderr}")
                
        else:
            logger.error(f"❌ COPY failed: {result.stderr}")
            
    except Exception as e:
        logger.error(f"❌ Error during test: {e}")
    finally:
        import os
        os.unlink(tmp_file_path)

def main():
    """Main function to run both tests"""
    logger.info("🚀 Starting XTDB COPY reproduction test...")
    
    # Test connection
    conn = connect_to_xtdb()
    if not conn:
        logger.error("❌ Cannot connect to XTDB. Make sure it's running.")
        return
    conn.close()
    
    logger.info("="*60)
    logger.info("TEST 1: COPY with both xt/id and _id")
    logger.info("="*60)
    test_with_xt_id()
    
    logger.info("\n" + "="*60)
    logger.info("TEST 2: COPY with only _id")
    logger.info("="*60)
    test_with_only_id()
    
    logger.info("\n" + "="*60)
    logger.info("📊 Test completed!")
    logger.info("Expected: Test 1 COPY works but SELECT * fails")
    logger.info("Expected: Test 2 should work completely or fail at COPY")
    logger.info("="*60)

if __name__ == "__main__":
    main()

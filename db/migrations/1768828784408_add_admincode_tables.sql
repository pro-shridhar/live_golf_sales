-- Table for admin1CodesASCII.txt (history)
CREATE TABLE geonames_admin_code1_history (
    code VARCHAR(40),
    name TEXT,
    asciiname TEXT,
    geonameid INTEGER,
    sync_date TIMESTAMP WITH TIME ZONE  
);
-- Table for admin2Codes.txt (history)
CREATE TABLE geonames_admin_code2_history (
    code VARCHAR(40),
    name TEXT,
    asciiname TEXT,
    geonameid INTEGER,
    sync_date TIMESTAMP WITH TIME ZONE  
);

-- Main table for admin1CodesASCII.txt
CREATE TABLE IF NOT EXISTS geonames_admin_code1 (
    code VARCHAR(255),
    name VARCHAR(255),
    asciiname VARCHAR(255),
    geonameid BIGINT PRIMARY KEY,
    sync_date TIMESTAMP WITH TIME ZONE  
);

-- Main table for admin2Codes.txt
CREATE TABLE IF NOT EXISTS geonames_admin_code2 (
    code VARCHAR(255),
    name VARCHAR(255),
    asciiname VARCHAR(255),
    geonameid BIGINT PRIMARY KEY,
    sync_date TIMESTAMP WITH TIME ZONE  
);

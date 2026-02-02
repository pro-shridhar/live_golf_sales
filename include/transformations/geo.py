from datetime import datetime
import pandas as pd



def preprocess_geo_location(
    df: pd.DataFrame,
    sync_date: datetime,
    is_deleted: bool = False
) -> pd.DataFrame:
    """
    Preprocess a chunk of GeoNames country-level data in DataFrame,
    converting types and adding ETL tracking columns.

    Args:
        df: DataFrame chunk with GeoNames data
        sync_date: Timestamp representing when data was fetched/ingested

    Returns:
        pd.DataFrame with parsed types and ETL metadata columns added.
    """
    # Convert latitude and longitude to numeric (coerce errors to NaN)
    df["latitude"] = pd.to_numeric(df["latitude"], errors='coerce')
    df["longitude"] = pd.to_numeric(df["longitude"], errors='coerce')

    # Filter rows with valid latitude and longitude ranges
    df = df[
        df["latitude"].between(-90, 90, inclusive='both') &
        df["longitude"].between(-180, 180, inclusive='both')
    ].dropna(subset=["latitude", "longitude"])

    # Convert specified columns to numeric, coercing errors to NaN
    int_cols = ["geoname_id", "population", "elevation", "dem"]
    for col in int_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Convert modification_date column to datetime.date type
    if "modification_date" in df.columns:
        df["modification_date"] = pd.to_datetime(df["modification_date"], errors='coerce').dt.date  

    # Convert NaN in cc2, admin3_code, admin4_code to <NA> and cast to pandas nullable string dtype
    for col in ["alternatenames","cc2","admin1_code", "admin2_code","admin3_code", "admin4_code"]:
        if col in df.columns:
            df[col] = df[col].astype("string") 

    # Convert NaN in elevation to pandas nullable integer dtype Int64
    if "elevation" in df.columns:
        df["elevation"] = df["elevation"].where(df["elevation"].notna(), pd.NA).astype("Int64")
      

    # Add ETL tracking columns
    df["sync_date"] = sync_date
    df["is_deleted"] = is_deleted

    return df


def preprocess_admin_codes(df: pd.DataFrame, sync_date: datetime) -> pd.DataFrame:
    """
    Preprocess a chunk of admin1CodesASCII.txt or admin2Codes.txt data,
    ensuring key columns are strings and adding sync_date.

    Args:
        df: DataFrame chunk with admin codes data
        sync_date: Timestamp to add as sync_date column

    Returns:
        pd.DataFrame with string-typed columns and sync_date.
    """
    df["geonameid"] = df["geonameid"].astype(int)

    str_cols = ["code", "name", "asciiname"]
    for col in str_cols:
        if col in df.columns:
            df[col] = df[col].astype("string")

    df["sync_date"] = sync_date

    return df
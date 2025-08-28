import os
import pandas as pd
from sqlalchemy import create_engine, text

def load_csv_from_s3(bucket_name, file_key, table_name, engine):
    """
    Reads a CSV file from S3 and loads its data into a PostgreSQL table.
    """
    print(f"Loading data from s3://{bucket_name}/{file_key} into '{table_name}' table...")
    
    # Construct the full S3 path
    s3_path = f"s3://{bucket_name}/{file_key}"
    
    # Use Pandas to read directly from the S3 path
    df = pd.read_csv(s3_path)
    df.to_sql(table_name, engine, if_exists='replace', index=False)
    print(f"Successfully loaded {len(df)} rows.")


def main():
    """
    Main function to run the ETL process from S3 to RDS.
    """
    # --- Configuration ---
    bucket_name = 's3-ecommerce-raw-data' # <-- IMPORTANT: REPLACE THIS

    # --- Connection Details ---
    db_user = os.getenv('POSTGRES_USER')
    db_password = os.getenv('POSTGRES_PASSWORD')
    db_host = os.getenv('POSTGRES_HOST')
    db_port = os.getenv('POSTGRES_PORT')
    db_name = os.getenv('POSTGRES_DB')

    db_url = f"postgresql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"
    
    try:
        engine = create_engine(db_url)
        print("Successfully connected to the PostgreSQL database.\n")

        # Define the files in S3 and their target table names
        files_to_load = {
            'olist_customers_dataset.csv': 'customers',
            'olist_geolocation_dataset.csv': 'geolocation',
            'olist_order_items_dataset.csv': 'order_items',
            'olist_order_payments_dataset.csv': 'order_payments',
            'olist_order_reviews_dataset.csv': 'order_reviews',
            'olist_orders_dataset.csv': 'orders',
            'olist_products_dataset.csv': 'products',
            'olist_sellers_dataset.csv': 'sellers',
            'product_category_name_translation.csv': 'product_category_name_translation'
        }

        # Loop through and load each file
        for file_key, table_name in files_to_load.items():
            load_csv_from_s3(bucket_name, file_key, table_name, engine)

        print("\nETL process for loading all raw data from S3 completed successfully.")

    except Exception as e:
        print(f"An error occurred: {e}")


if __name__ == "__main__":
    main()
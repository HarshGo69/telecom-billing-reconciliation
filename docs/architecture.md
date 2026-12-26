# Architecture (planned)

    Oracle (customers, plans) --> IDMC --> Databricks
    RDS Postgres (billing)    --> IDMC --> Databricks
    S3 (call records)         --> upload script --> Databricks volume

Databricks: bronze -> silver -> gold -> Power BI

This project was updated to use the new database source provided by the user: eduguide(3).sql.

To keep the existing backend/frontend code working without a full API rewrite,
backend/database/eduguide.sql now contains a compatibility-mapped schema built
from the new source data.

Files:
- eduguide.sql: import file used by the current Flask app.
- eduguide_new_schema_source.sql: original new SQL source provided by the user.

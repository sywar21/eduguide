from flask_jwt_extended import JWTManager
from flask_sqlalchemy import SQLAlchemy

# SQLAlchemy instance shared across the application
# expire_on_commit is disabled to make API serialization easier.
db = SQLAlchemy(session_options={"expire_on_commit": False})

# JWT manager used for access-token authentication.
jwt = JWTManager()

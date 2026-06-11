

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-f063ed183eb142fcbd79c98eb333e558-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODExNzA1MTIsInAiOnsicm9hIjp7Im5zIjpbIjAxOWViNjA5LTE4MDEtNzkwMC04NDBhLTFhNzkyOGM1ZmQxMyJdfSwicnciOnsibnMiOlsiMDE5ZWI2MDktMTgwMS03OTAwLTg0MGEtMWE3OTI4YzVmZDEzIl19fSwicmlkIjoiOWE4ZTljOWQtMTRlYy00MTFiLTg5Y2UtMjFlMGRmNzM3MGNkIn0.TmMLK3gwoPIx69PfabZ77URTLEFhJdQ8IIaBgCVzd9NdJU2mbTE1Clcxl79HaUd5o5stLNFDud_9K0-OAvfFCw",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()


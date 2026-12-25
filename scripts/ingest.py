from riskplatform.db.connection import get_engine
from riskplatform.pipeline.ingest import ingest

n = ingest(get_engine())
print(f"Upserted {n} price rows")
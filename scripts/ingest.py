import logging

from riskplatform.db.connection import get_engine
from riskplatform.pipeline.ingest import ingest

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

n = ingest(get_engine())
print(f"Upserted {n} price rows")
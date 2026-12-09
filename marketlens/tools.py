"""Phase 9 interface: deterministic read-only evidence tools; not an LLM agent."""
import json
from marketlens.catalog import TABLES

def list_tools():
    return [{'name':'read_research_table','description':'Read an allowlisted snapshot table with optional exact filters. Returns evidence and bounded rows.','parameters':{'table':list(TABLES),'filters':'optional mapping of column to exact scalar','limit':'1–100'}}]

def read_research_table(catalog, table, filters=None, limit=30):
    if type(limit) is not int or not 1<=limit<=100: raise ValueError('limit must be 1–100')
    df=catalog.table(table)
    for key,value in (filters or {}).items():
        if key not in df or not isinstance(value,(str,int,float,bool)): raise ValueError('Invalid filter')
        df=df[df[key]==value]
    return {'evidence':catalog.evidence(table),'matched_rows':len(df),'truncated':len(df)>limit,'rows':json.loads(df.head(limit).to_json(orient='records')),'limitations':['Historical reference prices; hypothetical costs; no live execution','Model disagreement is not epistemically justified ambiguity','Phase 7.1 intervals are post-hoc, subset-specific and not multiplicity-adjusted']}

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from tools.check_evidence import evidence_for
from tools.search_knowledge import DEFAULT_KNOWLEDGE


app = FastAPI(title='MiniMind 查资料')


class EvidenceQuery(BaseModel):
    query: str = Field(min_length=1, max_length=500)


@app.get('/', include_in_schema=False)
def home():
    return FileResponse(Path(__file__).with_name('index.html'))


@app.post('/api/evidence')
def check_evidence(request: EvidenceQuery):
    query = request.query.strip()
    if not query:
        raise HTTPException(status_code=422, detail='请输入问题。')
    return evidence_for(DEFAULT_KNOWLEDGE, query)

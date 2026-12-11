from pathlib import Path
import pytest
from app.rag import load_chunks, validate
from app.main import app
from fastapi.testclient import TestClient

chunks=load_chunks(Path(__file__).resolve().parents[1]/'policies')

def test_documents():
    assert len({c.doc_id for c in chunks})==10

def test_citation():
    result=validate(' q ',{'answered':True,'answer':'test','citations':[{'id':0,'quote':chunks[0].text}]},chunks)
    assert result['question']==' q '
    assert result['citations'][0]['doc_id']==chunks[0].doc_id

def test_invalid_quote():
    with pytest.raises(ValueError):
        validate('q',{'answered':True,'answer':'test','citations':[{'id':0,'quote':'invented quote'}]},chunks)

def test_refusal():
    assert validate('q',{'answered':False},chunks)['citations']==[]

class Fake:
    def ask(self,q):
        if q=='fail': raise RuntimeError()
        return validate(q,{'answered':False},chunks)

def test_api():
    app.state.rag=Fake()
    client=TestClient(app)
    assert client.get('/health').json()=={'status':'ok'}
    for body in ({},{'question':''},{'question':'x'*1001},{'question':123}):
        response=client.post('/ask',json=body)
        assert response.status_code==422 and 'error' in response.json()
    assert client.post('/ask',json={'question':'q'}).json()['answered'] is False
    assert client.post('/ask',json={'question':'fail'}).status_code==500

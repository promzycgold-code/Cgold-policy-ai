"""Run actual API requests; manually grade answers against source policies."""
import csv
import os
import time
import httpx
from dotenv import load_dotenv
load_dotenv()
FIELDS=['id','question','answered','answer','citations','outcome','notes']

def main():
    base=os.getenv('API_URL',f'http://127.0.0.1:{os.getenv("PORT","8000")}')
    with open('test_questions.csv',encoding='utf-8') as source, open('results.csv','w',newline='',encoding='utf-8') as target, httpx.Client(timeout=60) as client:
        writer=csv.DictWriter(target,fieldnames=FIELDS);writer.writeheader()
        for row in csv.DictReader(source):
            try:
                response=client.post(base+'/ask',json={'question':row['question']});response.raise_for_status();data=response.json()
                row.update(answered=str(data['answered']).lower(),answer=data['answer'],citations=';'.join(dict.fromkeys(c['doc_id']+'#'+c['section'] for c in data['citations'])),outcome='',notes='')
            except (httpx.HTTPError,ValueError,KeyError) as exc:
                row.update(answered='',answer='',citations='',outcome='incorrect',notes=f'API request failed: {type(exc).__name__}; rerun after fixing')
            writer.writerow(row);target.flush();print(row['id'],row['answer'] or row['notes'])
            time.sleep(float(os.getenv('EVAL_DELAY','0')))
    print('Review results.csv against policies and fill outcome and notes. Do not submit ungraded rows.')

if __name__=='__main__': main()

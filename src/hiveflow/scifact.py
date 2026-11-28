"""Public SciFact retrieval/view and separate offline evidence scoring.

No model-facing object loads the evidence labels or cited-document shortcut.
This is an open-retrieval preflight, not an active-provenance benchmark.
"""
from collections import Counter
import hashlib
import io
import json
import math
from pathlib import Path
import re
import tarfile
import urllib.request

from .common import atomic_json, digest, require_colab


LABELS = {'SUPPORT','CONTRADICT'}


def prepare_scifact(destination, url, expected_sha256, expected_bytes):
    """Download data only, check bytes before parsing, never execute vendor code."""
    require_colab()
    destination=Path(destination)
    destination.mkdir(parents=True,exist_ok=True)
    archive=destination/'source.tar.gz'
    if not archive.exists():
        with urllib.request.urlopen(url,timeout=60) as response:
            data=response.read(expected_bytes+1)
        if len(data)!=expected_bytes or hashlib.sha256(data).hexdigest()!=expected_sha256:
            raise RuntimeError('SciFact source archive mismatch')
        archive.write_bytes(data)
    data=archive.read_bytes()
    if len(data)!=expected_bytes or hashlib.sha256(data).hexdigest()!=expected_sha256:
        raise RuntimeError('SciFact cached source archive mismatch')
    wanted={'corpus.jsonl','claims_train.jsonl','claims_dev.jsonl','claims_test.jsonl'}
    contents={}
    with tarfile.open(fileobj=io.BytesIO(data),mode='r:gz') as package:
        for member in package.getmembers():
            parts=Path(member.name).parts
            if member.issym() or member.islnk() or member.name.startswith('/') or '..' in parts:
                raise RuntimeError('unsafe dataset archive member')
            if not member.isfile() or len(parts)!=2 or parts[0]!='data' or parts[1] not in wanted:
                continue
            if parts[1] in contents:
                raise RuntimeError('duplicate dataset archive member')
            contents[parts[1]]=package.extractfile(member).read()
    if set(contents)!=wanted:
        raise RuntimeError('SciFact archive schema mismatch')
    hashes={}
    counts={}
    for name,raw in contents.items():
        target=destination/name
        if target.exists() and target.read_bytes()!=raw:
            raise RuntimeError('refusing to overwrite changed dataset bytes')
        target.write_bytes(raw)
        hashes[name]=hashlib.sha256(raw).hexdigest()
        rows=[json.loads(line) for line in raw.decode('utf-8').splitlines() if line.strip()]
        counts[name]=len(rows)
        if name.startswith('claims_'):
            public=destination/('public_'+name)
            text=''.join(json.dumps({'id':r['id'],'claim':r['claim']},ensure_ascii=False)+'\n' for r in rows)
            if public.exists() and public.read_text(encoding='utf-8')!=text:
                raise RuntimeError('refusing to overwrite changed public view')
            public.write_text(text,encoding='utf-8')
            hashes[public.name]=hashlib.sha256(public.read_bytes()).hexdigest()
    manifest={'url':url,'archive_sha256':expected_sha256,'archive_bytes':expected_bytes,
              'hashes':hashes,'counts':counts,'scope':'original unique-claim rows; not HF exploded evidence rows',
              'licence':'Claims/evidence CC BY 4.0; abstracts ODC-By 1.0; code Apache 2.0, per pinned SciFact LICENSE.md',
              'licence_source':'https://github.com/allenai/scifact/blob/68b98a56d93e0f9da0d2aab4e6c3294699a0f72e/LICENSE.md'}
    atomic_json(destination/'source-manifest.json',manifest)
    return manifest


def read_jsonl(path):
    return [json.loads(line) for line in Path(path).read_text(encoding='utf-8').splitlines() if line.strip()]


class SciFactView:
    """Receives corpus and pre-stripped public claims, never a gold-file path."""
    def __init__(self,corpus_path,public_claims_path):
        docs=read_jsonl(corpus_path)
        self.docs={str(d['doc_id']):{'doc_id':str(d['doc_id']),'title':d['title'],
                                    'abstract':list(d['abstract'])} for d in docs}
        if len(self.docs)!=len(docs):
            raise ValueError('duplicate corpus document')
        rows=read_jsonl(public_claims_path)
        if any(set(r)!={'id','claim'} for r in rows):
            raise ValueError('public claim view contains nonpublic fields')
        self.claims={str(r['id']):{'id':r['id'],'claim':r['claim']} for r in rows}
        if len(rows)!=len(self.claims):
            raise ValueError('duplicate public claim')
        self.term_counts={k:Counter(self.terms(d['title']+' '+' '.join(d['abstract']))) for k,d in self.docs.items()}
        self.document_frequency=Counter(t for counts in self.term_counts.values() for t in counts)
        self.average_length=sum(sum(x.values()) for x in self.term_counts.values())/max(1,len(self.docs))

    @staticmethod
    def terms(text):
        return re.findall(r'[a-z0-9]+',text.lower())

    def retrieve(self,claim_id,top_k=3):
        if type(top_k) is not int or not 1<=top_k<=10:
            raise ValueError('top_k must be 1..10')
        query=set(self.terms(self.claims[str(claim_id)]['claim']))
        total=len(self.docs)
        ranked=[]
        for doc_id,counts in self.term_counts.items():
            length=sum(counts.values())
            score=0.
            for term in query:
                frequency=counts.get(term,0)
                if frequency:
                    df=self.document_frequency[term]
                    idf=math.log(1+(total-df+.5)/(df+.5))
                    score+=idf*frequency*2.2/(frequency+1.2*(.25+.75*length/self.average_length))
            ranked.append((score,doc_id))
        ranked.sort(key=lambda x:(-x[0],int(x[1])))
        return [{'doc_id':k,'score':s,'title':self.docs[k]['title']} for s,k in ranked[:top_k]]

    def document(self,doc_id):
        d=self.docs[str(doc_id)]
        return {'doc_id':d['doc_id'],'title':d['title'],
                'sentences':[{'id':i,'text':text} for i,text in enumerate(d['abstract'])]}


def validate_evidence(obj,documents):
    """Reject malformed or unsupported references; never salvage a partial answer."""
    if not isinstance(obj,dict) or set(obj)!={'evidence'} or not isinstance(obj['evidence'],dict):
        raise ValueError('expected one evidence mapping')
    sizes={str(d['doc_id']):len(d['sentences']) for d in documents}
    result={}
    for doc_id,prediction in obj['evidence'].items():
        if doc_id not in sizes or not isinstance(prediction,dict) or set(prediction)!={'label','sentences'}:
            raise ValueError('invalid document reference or prediction fields')
        label=prediction['label']
        sentences=prediction['sentences']
        if label not in LABELS or not isinstance(sentences,list) or not 1<=len(sentences)<=3:
            raise ValueError('invalid evidence label or rationale count')
        if any(type(i) is not int or not 0<=i<sizes[doc_id] for i in sentences) or len(set(sentences))!=len(sentences):
            raise ValueError('invalid rationale sentence reference')
        result[doc_id]={'label':label,'sentences':list(sentences)}
    return result


def validate_predictions(obj,documents):
    """One common per-document contract, including explicit insufficient evidence."""
    if not isinstance(obj,dict) or set(obj)!={'predictions'} or not isinstance(obj['predictions'],list):
        raise ValueError('expected predictions list with one record per supplied document')
    expected={str(d['doc_id']) for d in documents}
    if len(obj['predictions'])!=len(expected):
        raise ValueError('one prediction is required for every supplied document')
    seen=set()
    evidence={}
    for row in obj['predictions']:
        if not isinstance(row,dict) or set(row)!={'doc_id','label','sentences'}:
            raise ValueError('prediction requires doc_id, label and sentences')
        if type(row['doc_id']) not in (str,int):
            raise ValueError('doc_id must identify a supplied document')
        doc_id=str(row['doc_id'])
        if doc_id not in expected or doc_id in seen:
            raise ValueError('unknown or duplicated document')
        seen.add(doc_id)
        if row['label']=='NOT_ENOUGH_INFO':
            if row['sentences']!=[]:
                raise ValueError('NOT_ENOUGH_INFO requires empty sentences')
        else:
            evidence[doc_id]={'label':row['label'],'sentences':row['sentences']}
    return validate_evidence({'evidence':evidence},documents)


def score_evidence(gold,prediction,retrieved_ids):
    """Offline diagnostic following the published abstract/sentence rules.

    Counts, rather than averages of per-claim F1, support pooled metrics. This
    implementation needs reference-scorer parity before leaderboard claims.
    """
    expected=gold['evidence']
    abstract_correct=0
    sentence_correct=0
    gold_sentences=0
    for doc_id,sets in expected.items():
        if any(x['label']!=sets[0]['label'] for x in sets):
            raise ValueError('mixed gold labels within an abstract')
        gold_sentences+=len(set(i for x in sets for i in x['sentences']))
    for doc_id,p in prediction.items():
        sets=expected.get(doc_id,[])
        if not sets or p['label']!=sets[0]['label']:
            continue
        first=set(p['sentences'][:3])
        if any(set(x['sentences']).issubset(first) for x in sets):
            abstract_correct+=1
        complete=[set(x['sentences']) for x in sets if set(x['sentences']).issubset(p['sentences'])]
        sentence_correct+=len(set().union(*complete)) if complete else 0
    return {'gold_abstracts':len(expected),'predicted_abstracts':len(prediction),
            'correct_abstracts':abstract_correct,'gold_sentences':gold_sentences,
            'predicted_sentences':sum(len(p['sentences']) for p in prediction.values()),
            'correct_sentences':sentence_correct,
            'retrieved_gold_abstracts':len(set(expected)&set(retrieved_ids)),
            'exact_abstract_label_set_match':set((k,p['label']) for k,p in prediction.items())==
                 set((k,sets[0]['label']) for k,sets in expected.items()),
            'complete_abstract_success':abstract_correct==len(prediction)==len(expected),
            'empty_gold':not bool(expected),'empty_prediction':not bool(prediction)}


def summarize_scores(rows):
    totals={k:sum(r['score'][k] for r in rows) for k in (
        'gold_abstracts','predicted_abstracts','correct_abstracts',
        'gold_sentences','predicted_sentences','correct_sentences','retrieved_gold_abstracts')}
    for prefix in ('abstract','sentence'):
        word='abstracts' if prefix=='abstract' else 'sentences'
        correct=totals['correct_'+word]
        predicted=totals['predicted_'+word]
        gold=totals['gold_'+word]
        precision=correct/predicted if predicted else 0.
        recall=correct/gold if gold else 0.
        totals[prefix+'_precision']=precision
        totals[prefix+'_recall']=recall
        totals[prefix+'_f1']=2*precision*recall/(precision+recall) if precision+recall else 0.
    return {**totals,'episodes':len(rows),'errors':sum(bool(r.get('error')) for r in rows),
            'exact_abstract_label_sets':sum(r['score']['exact_abstract_label_set_match'] and not r.get('error') for r in rows),
            'complete_abstract_successes':sum(r['score']['complete_abstract_success'] and not r.get('error') for r in rows),
            'empty_gold_episodes':sum(r['score']['empty_gold'] for r in rows),
            'correct_empty_outputs':sum(r['score']['empty_gold'] and r['score']['empty_prediction'] and not r.get('error') for r in rows),
            'scope':'development preflight; no confirmation or leaderboard claim'}

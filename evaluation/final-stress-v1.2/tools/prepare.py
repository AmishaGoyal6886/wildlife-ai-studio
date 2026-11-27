from pathlib import Path
import csv,json,hashlib,html,re,shutil,urllib.request,concurrent.futures
import numpy as np,soundfile as sf,soxr
import time,base64,subprocess
R=Path('work/stress-final');A=R/'audio';P=Path('outputs/WildlifeAI_V3/product');D=Path('C:/Users/Tarang/Downloads')
meta={x['title'][5:]:x.get('imageinfo',[{}])[0] for x in json.loads((R/'source-metadata.json').read_text(encoding='utf-8'))['query']['pages'].values()}
cases=[]
def retrieve_cached(url,path):
 if path.exists() and path.stat().st_size>44:return
 if url.startswith('https://raw.githubusercontent.com/'):
  parts=url.split('/');api=f'https://api.github.com/repos/{parts[3]}/{parts[4]}/contents/'+ '/'.join(parts[6:])+'?ref='+parts[5]
  response=subprocess.run(['gh','api',api.replace('https://api.github.com/','')],capture_output=True,text=True,check=True,timeout=30)
  payload=json.loads(response.stdout)
  path.write_bytes(base64.b64decode(payload['content']));return
 last=None
 for attempt in range(3):
  try:
   req=urllib.request.Request(url,headers={'User-Agent':'WildlifeAIStudioResearch/1.2'})
   with urllib.request.urlopen(req,timeout=20) as response:data=response.read()
   path.write_bytes(data);return
  except (OSError,urllib.error.URLError) as exc:
   last=exc
   if attempt<2:time.sleep(3*(attempt+1))
 raise last
def add(path,exposure,category,truth=None,source='',license='Source terms; recording not redistributed',label_scope='recording focal label',**kw):
 path=Path(path);i=len(cases)+1;dst=A/(f'{i:02d}-'+path.name)
 if path.resolve()!=dst.resolve():shutil.copyfile(path,dst)
 c=dict(id=f'{i:02d}',file=str(dst.resolve()),filename=dst.name,exposure=exposure,category=category,truth=truth,label_scope=label_scope,source=source,license=license,sha256=hashlib.sha256(dst.read_bytes()).hexdigest(),**kw);cases.append(c);return c
sources={x['filename']:x for x in json.loads(Path('work/unified/protocol.json').read_text(encoding='utf-8'))['cases']}
known=[('Indian_Peafowl.ogg','indian_wildlife',['Pavo cristatus']),('Birds_forest.ogg','natural_soundscape',None),('Nature_sounds_ambience_in_a_Dordogne_pond.ogg','natural_soundscape',None),('Rapid-Acoustic-Survey-for-Biodiversity-Appraisal-pone.0004065.s013.ogg','simulated_chorus',None),('House_Sparrow.ogg','supported_species',['Passer domesticus']),('XC1039628 - Scinax nasicus.mp3','supported_species',['Scinax nasicus']),('XC433998 - Rufous Gnateater - Conopophaga lineata.mp3','supported_species',['Conopophaga lineata']),('181021_0019_Common_Tailorbird.wav','indian_wildlife',['Orthotomus sutorius'])]
for file,cat,truth in known:
 c=sources[file];add(D/file,'known',cat,truth,c['source'],label_scope='coarse scene labels; no exhaustive species ground truth' if truth is None else 'source focal species; backgrounds not exhaustive')
add('work/unified/audio/Turdus_merula.ogg','known','outside_specialized',['Turdus merula'],'https://commons.wikimedia.org/wiki/File:Turdus_merula.ogg','CC BY-SA 3.0 / GFDL; Mazarin07')
add('work/media102/single-species.wav','known','supported_species',['Guyalna cuta'],'Existing private labeled development fixture','Private; do not redistribute')
tax={x['primary_label']:x for x in csv.DictReader((P/'assets/model/taxonomy.csv').open(encoding='utf-8-sig'))}
labels=[tax[x]['scientific_name'] for x in ['24279','24321','555146','65380','66971']]
add('work/media102/overlapping-species.wav','known','annotated_overlap',labels,'Existing private BirdCLEF development interval; original per-window annotations','Private; do not redistribute',label_scope='complete project annotation for this five-second interval')
new=[('Indian Nightjar.ogg',['Caprimulgus asiaticus'],'indian_wildlife'),('CommonMynaCalls.ogg',['Acridotheres tristis'],'indian_wildlife'),('Rana temporaria 120329-015849.ogg',['Rana temporaria'],'frog'),('Corvus corax - Northern Raven XC496700.mp3',['Corvus corax'],'noisy_wildlife'),('Parus major - Great Tit XC538934.mp3',['Parus major'],'outside_specialized'),('Eudynamys scolopaceus - Asian Koel XC476378.mp3',['Eudynamys scolopaceus'],'indian_wildlife'),('Beethoven Moonlight 2nd movement.ogg',[],'music'),('JOHN MICHEL CELLO-J S BACH CELLO SUITE 1 in G Prelude.ogg',[],'music')]
def fetch(t):
 name=t[0];path=A/('source-'+name.replace(' ','_'));i=meta[name]
 if path.exists() and path.stat().st_size==i['size']:return name,path
 time.sleep(3)
 req=urllib.request.Request(i['url'],headers={'User-Agent':'WildlifeAIStudioResearch/1.2 (academic audio evaluation)'})
 try:
  with urllib.request.urlopen(req,timeout=45) as u:path.write_bytes(u.read())
 except urllib.error.HTTPError as e:
  print('Download blocked',name,e.code,'retry-after',e.headers.get('Retry-After'));raise
 return name,path
with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:downloaded=dict(pool.map(fetch,new))
for name,truth,cat in new:
 path=downloaded[name];i=meta[name];e=i['extmetadata'];limit=15 if cat=='music' else 30
 with sf.SoundFile(path) as f:rate=f.samplerate;duration=len(f)/rate;wave=f.read(min(len(f),int(rate*limit)),dtype='float32',always_2d=True).mean(1)
 transform='Original file'
 if duration>limit:
  derivative=A/('excerpt-'+name.rsplit('.',1)[0].replace(' ','_')+'.wav');sf.write(derivative,soxr.resample(wave,rate,32000),32000);path=derivative;transform=f'First {limit} seconds, mono 32 kHz PCM16; no prediction-based segment selection'
 author=html.unescape(re.sub('<[^>]+>','',e.get('Artist',{}).get('value','')))
 add(path,'new_external',cat,truth,i['descriptionurl'],e.get('LicenseShortName',{}).get('value',''),author=author,transform=transform,original_seconds=duration,label_scope='source focal species; backgrounds not exhaustive' if truth else 'music-only performance; negative for wildlife')
e=meta['BioAcoustica 991 3 Gryllus campestris 142r3.flac']['extmetadata'];add(A/'Gryllus_campestris.wav','new_external','insect',['Gryllus campestris'],meta['BioAcoustica 991 3 Gryllus campestris 142r3.flac']['descriptionurl'],e['LicenseShortName']['value'],transform='First 15 seconds of taxonomically identified BioAcoustica sound recording; mono 32 kHz PCM16')
for file,key,truth,cat in [('Passer_domesticus_-_House_Sparrow_XC124181.ogg','Passer domesticus - House Sparrow XC124181.ogg',['Passer domesticus'],'supported_species'),('RainforestDawnChorus_Selaliparai_DM.ogg','RainforestDawnChorus Selaliparai DM.ogg',None,'natural_soundscape')]:
 i=meta[key];add(D/file,'new_external',cat,truth,i['descriptionurl'],i['extmetadata']['LicenseShortName']['value'],label_scope='source focal species; backgrounds not exhaustive' if truth else 'natural chorus; no exhaustive species annotation')
rows=list(csv.DictReader(open('work/exploration/esc50.csv')))
for cat in ['dog','cat','frog','crickets','rain','wind','engine','car_horn','train','siren']:
 row=sorted([x for x in rows if x['fold']=='3' and x['category']==cat],key=lambda x:x['filename'])[0]
 url='https://raw.githubusercontent.com/karolpiczak/ESC-50/master/audio/'+row['filename'];path=A/('source-'+row['filename']);retrieve_cached(url,path)
 truth=None if cat in ['dog','cat','frog','crickets'] else []
 add(path,'new_external',cat,truth,url,'CC BY-NC 3.0',source_recording=row['src_file'],label_scope='coarse event annotation; not exhaustive species truth' if truth is None else 'nominal non-wildlife event label; incidental wildlife not exhaustively annotated')
for digit,speaker in [('7','george'),('8','lucas'),('6','jackson')]:
 name=f'{digit}_{speaker}_20.wav';url='https://raw.githubusercontent.com/Jakobovski/free-spoken-digit-dataset/master/recordings/'+name;path=A/name;retrieve_cached(url,path)
 add(path,'new_external','speech',[],url,'CC BY-SA 4.0',label_scope='spoken digit; negative for wildlife')
# Transformations fixed before any prediction. Derivatives are not independent observations.
def load(c,seconds=10):
 with sf.SoundFile(c['file']) as f:y=f.read(int(seconds*f.samplerate),dtype='float32',always_2d=True).mean(1);rate=f.samplerate
 y=soxr.resample(y,rate,32000)[:int(seconds*32000)];return np.pad(y,(0,int(seconds*32000)-len(y)))
def find(species):return next(c for c in cases if c['exposure']=='new_external' and c.get('truth')==[species])
triples=[find(x) for x in ['Acridotheres tristis','Rana temporaria','Gryllus campestris']]
wave=sum(load(c)*(.2/max(float(abs(load(c)).max()),1e-8)) for c in triples)
path=A/'new-bird-frog-insect-overlap.wav';sf.write(path,wave,32000);add(path,'derived_new','synthetic_overlap',[x['truth'][0] for x in triples],'Mix of test IDs '+','.join(c['id'] for c in triples),'Private derived test; original component licenses retained',label_scope='construction target labels, incidental background labels incomplete',components=[c['id'] for c in triples])
for snr in [0,-5]:
 bird=find('Acridotheres tristis');noise=next(c for c in cases if c['category']=='engine');a=load(bird);b=load(noise);a=a/max(np.sqrt(np.mean(a*a)),1e-8);b=b/max(np.sqrt(np.mean(b*b)),1e-8);mix=a+b*10**(-snr/20);mix=mix*.8/max(abs(mix).max(),1e-8)
 path=A/f'myna-engine-snr{snr}.wav';sf.write(path,mix,32000);add(path,'derived_new','noisy_wildlife',['Acridotheres tristis'],'Mix of test IDs '+bird['id']+' and '+noise['id'],'Private derived test',snr_db=snr,components=[bird['id'],noise['id']],label_scope='known construction target; incidental background labels incomplete')
for name,y in [('digital-silence.wav',np.zeros(160000)),('near-silent-noise.wav',np.random.default_rng(1200).normal(0,1e-7,160000))]:
 path=A/name;sf.write(path,y,32000,subtype='FLOAT');add(path,'synthetic','silence',[],'Synthetic fixture, RNG seed 1200','CC0',label_scope='known no wildlife')
for name,content,expected in [('malformed.wav',b'not a wave file',422),('truncated.mp3',b'ID3'+b'\x00'*12,422),('empty.wav',b'',0)]:
 path=A/name;path.write_bytes(content);add(path,'invalid','malformed',None,'Synthetic malformed input','CC0',expected_status=expected,label_scope='input validation only')
focal=set(str(x) for x in np.load(P/'assets/model/independent_five_second_champion/focal_classes.npy'));focalnames={tax[x]['scientific_name'] for x in focal};nativenames={x['scientific'] for x in json.loads((P/'backend/native_taxonomy.json').read_text(encoding='utf-8'))['entries']}
for c in cases:
 c['focal_membership']={s:s in focalnames for s in c['truth'] or []};c['native_membership']={s:s in nativenames for s in c['truth'] or []}
 if c['exposure']!='invalid':
  with sf.SoundFile(c['file']) as f:c['seconds']=len(f)/f.samplerate
protocol=dict(id='final-browser-stress-v1.2',frozen_before_predictions=True,rule='No retraining, tuning or decision-rule changes; only confirmed software defects may be repaired and separately retested.',evaluation='Report known/new external/derived/synthetic separately. Exact target labels support primary and rank metrics; coarse scenes do not. Historical threshold alerts are separate from exploratory candidates. Measure HTTPS end-to-end latency, not isolated model CPU time.',app_commit='c2c5db7',policy_sha256=hashlib.sha256((P/'backend/unified_policy.json').read_bytes()).hexdigest(),cases=cases)
(R/'protocol.json').write_text(json.dumps(protocol,indent=2),encoding='utf-8');print('Frozen cases',len(cases));print('Groups',{e:sum(c['exposure']==e for c in cases) for e in sorted({c['exposure'] for c in cases})});print('New named labels',[(c['id'],c['truth'],c['focal_membership']) for c in cases if c['exposure']=='new_external' and c['truth']])

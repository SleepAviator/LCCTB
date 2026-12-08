import concurrent.futures,csv,json,os,subprocess,threading,time,urllib.request,urllib.error
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BASE=os.environ.get('OLLAMA_URL','http://127.0.0.1:11515').rstrip('/')
MODELS=os.environ.get('BENCHMARK_MODELS','qwen4:35b-a3b-bf16,qwen4:latest').split(',')
LEVELS=[1,2,4,8,16]
FIELDS=['model','concurrency','round','request','status','error','elapsed_s','ttft_s','prompt_tokens','output_tokens','eval_s','decode_tps','wall_start','wall_end']
lock=threading.Lock();stop=threading.Event()
prompt=''.join('Record %05d: A transport monitoring pipeline ingests camera frames, records timestamps, validates coordinates, and writes immutable audit records. Use the complete sequence when answering.\n'%i for i in range(400))+'\nSummarize the responsibilities in exactly four short sentences.\n'
(ROOT/'protocol.json').write_text(json.dumps({'prompt_chars':len(prompt),'records':400,'context_limit':32768,'output_limit':128,'concurrency':LEVELS,'rounds':3,'warmup':1,'temperature':0,'server_parallel':16,'timing':'wall includes queue, prefill and generation; throughput uses output tokens divided by group wall time','prompt':'synthetic repeated transport pipeline records; measured tokens reported per request'},indent=2))
def api(path,data=None,timeout=1800):
 req=urllib.request.Request(BASE+path,data=json.dumps(data).encode() if data is not None else None,headers={'Content-Type':'application/json'})
 return urllib.request.urlopen(req,timeout=timeout)
def telemetry():
 with (ROOT/'gpu_samples.csv').open('w',newline='') as f:
  w=csv.writer(f);w.writerow(['unix','index','memory_used_mib','gpu_util_percent','power_w']);f.flush()
  while not stop.wait(2):
   p=subprocess.run(['nvidia-smi','--query-gpu=index,memory.used,utilization.gpu,power.draw','--format=csv,noheader,nounits'],capture_output=True,text=True)
   if p.returncode==0:
    for line in p.stdout.splitlines():w.writerow([time.time()]+[x.strip() for x in line.split(',')])
    f.flush()
def request(model,level,round_no,idx,barrier):
 payload={'model':model,'messages':[{'role':'user','content':prompt}],'stream':True,'think':False,'keep_alive':'15m','options':{'num_ctx':32768,'num_predict':128,'temperature':0,'seed':42}}
 barrier.wait();wall=time.time();start=time.monotonic();first=None;final={};error='';status='ok'
 try:
  with api('/api/chat',payload) as response:
   for line in response:
    event=json.loads(line)
    if event.get('message',{}).get('content') and first is None:first=time.monotonic()-start
    if event.get('error'):raise RuntimeError(event['error'])
    if event.get('done'):final=event
  if not final.get('done') or not final.get('eval_count'):raise RuntimeError('missing final token counts')
 except (OSError,ValueError,RuntimeError,urllib.error.URLError) as exc:
  status='error';error=str(exc)[:300]
 end=time.time();elapsed=time.monotonic()-start;es=final.get('eval_duration',0)/1e9;count=final.get('eval_count',0)
 row=[model,level,round_no,idx,status,error,round(elapsed,3),round(first,3) if first is not None else '',final.get('prompt_eval_count',''),count,round(es,4),round(count/es,3) if es else '',wall,end]
 with lock:
  with (ROOT/'runs.csv').open('a',newline='') as f:csv.writer(f).writerow(row)
  print('RESULT',json.dumps(dict(zip(FIELDS,row))),flush=True)
 return row
with (ROOT/'runs.csv').open('w',newline='') as f:csv.writer(f).writerow(FIELDS)
threading.Thread(target=telemetry,daemon=True).start()
try:
 for model in MODELS:
  print('WARMUP',model,flush=True)
  try:
   with api('/api/chat',{'model':model,'messages':[{'role':'user','content':'Reply OK'}],'stream':False,'think':False,'keep_alive':'15m','options':{'num_ctx':32768,'num_predict':8}},timeout=600) as r:json.load(r)
  except Exception as exc:
   print('WARMUP_FAILURE',model,str(exc),flush=True)
  for level in LEVELS:
   for repetition in range(1,4):
    print('START',model,level,repetition,flush=True);barrier=threading.Barrier(level)
    with concurrent.futures.ThreadPoolExecutor(max_workers=level) as pool:
     rows=list(pool.map(lambda i:request(model,level,repetition,i,barrier),range(level)))
    ok=[r for r in rows if r[4]=='ok'];duration=max(r[13] for r in rows)-min(r[12] for r in rows)
    print('GROUP',json.dumps({'model':model,'concurrency':level,'round':repetition,'completed':len(ok),'failed':level-len(ok),'wall_s':round(duration,2),'aggregate_tps':round(sum(r[9] for r in ok)/duration,2)}),flush=True)
  try:
   with api('/api/generate',{'model':model,'keep_alive':0},timeout=120) as r:r.read()
  except OSError as exc:print('UNLOAD_FAILED',str(exc),flush=True)
finally:stop.set()
print('BENCHMARK_COMPLETE',flush=True)

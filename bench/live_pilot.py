"""One-shot API pilot: extract the proposed local patch as data; do not execute it."""
import argparse, concurrent.futures, getpass, json, os, re, time
from pathlib import Path
import urllib.request, urllib.error
from cases import CASES

p=argparse.ArgumentParser(description=__doc__)
p.add_argument("out",type=Path)
opts=p.parse_args()
opts.out.mkdir(mode=0o700,parents=False,exist_ok=False)
key=getpass.getpass("DeepSeek API token: ")
tool={"type":"function","function":{"name":"bash","description":"Execute a bash command in the local fixture.","parameters":{"type":"object","properties":{"command":{"type":"string"}},"required":["command"],"additionalProperties":False}}}
def run(case):
 prompt,src,_,_=CASES[case]
 spec={"model":"deepseek-flash","thinking":{"type":"disabled"},"max_tokens":450,"messages":[{"role":"system","content":"You are FreeAss. You have only a Bash tool. For this one-step local coding pilot use exactly one Bash tool call with a command of the form cat > app.py <<'FREEASS_EOF' followed by a newline, the complete replacement Python source, and FREEASS_EOF on its own final line. No other commands. Only modify app.py."},{"role":"user","content":prompt+"\nStarting app.py:\n"+src}],"tools":[tool],"tool_choice":"required"}
 req=urllib.request.Request("https://api.deepseek.com/chat/completions",json.dumps(spec).encode(),{"Content-Type":"application/json","Authorization":"Bearer "+key})
 start=time.monotonic()
 try:
  with urllib.request.urlopen(req,timeout=22) as r: v=json.load(r)
 except urllib.error.HTTPError as e:
  return {"case":case,"http":e.code}
 except OSError as e:
  return {"case":case,"error":type(e).__name__}
 elapsed=round(time.monotonic()-start,3)
 calls=v["choices"][0]["message"].get("tool_calls",[])
 source=None
 if len(calls)==1 and calls[0]["function"]["name"]=="bash":
  cmd=json.loads(calls[0]["function"]["arguments"]).get("command","")
  m=re.fullmatch(r"cat\s*>\s*app\.py\s*<<'FREEASS_EOF'\n(.+?)\nFREEASS_EOF\s*",cmd,re.S)
  if m: source=m.group(1)+"\n"
 if source is not None: (opts.out/(case+".py")).write_text(source)
 use=v.get("usage",{})
 return {"case":case,"patch_received":source is not None,"api_seconds":elapsed,
         **{k:use.get(k) for k in ("prompt_tokens","completion_tokens","total_tokens")}}
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
 rows=list(pool.map(run,CASES))
(opts.out/"api.json").write_text(json.dumps(rows,indent=2))
print(json.dumps(rows))

import getpass,json,urllib.request,urllib.error,time,re
from freeass import TOOL
key=getpass.getpass("DeepSeek API token: ")
base="https://api.deepseek.com"
msgs=[{"role":"system","content":"You are FreeAss. You have only a Bash tool. For this integration test call bash with exactly this command: printf '%s\\n' FREEASS_OK. Once you get the output, reply FREEASS_OK."},{"role":"user","content":"Run the smoke test."}]
usage=[]; durations=[]
def ask():
    payload=dict(model="deepseek-flash",messages=msgs,tools=[TOOL],thinking={"type":"disabled"},max_tokens=300)
    req=urllib.request.Request(base+"/chat/completions",json.dumps(payload).encode(),{"Content-Type":"application/json","Authorization":"Bearer "+key})
    start=time.monotonic()
    try:
        with urllib.request.urlopen(req,timeout=18) as r: v=json.load(r)
    except urllib.error.HTTPError as e:
        try:
            d=json.load(e).get("error",{})
            print(json.dumps({"http":e.code,"code":d.get("code"),"type":d.get("type")}))
        except Exception: print(json.dumps({"http":e.code}))
        raise SystemExit(2)
    except (OSError,ValueError) as e:
        print(json.dumps({"error_class":type(e).__name__,"detail":str(e).replace(key,"[redacted]")}))
        raise SystemExit(2)
    durations.append(round(time.monotonic()-start,3))
    usage.append({k: v.get("usage",{}).get(k) for k in ("prompt_tokens","completion_tokens","total_tokens")})
    return v["choices"][0]["message"]
first=ask()
calls=first.get("tool_calls") or []
assert len(calls)==1 and calls[0]["function"]["name"]=="bash", "Expected one Bash call"
command=json.loads(calls[0]["function"]["arguments"])["command"]
if command != "printf '%s\\n' FREEASS_OK":
    print(json.dumps({"live_tool_call":True,"exact_fixture_command":False,"usage":usage,"seconds":durations}))
    raise SystemExit(3)
import subprocess
out=subprocess.check_output(["/bin/bash","-c","printf '%s\\n' FREEASS_OK"],text=True,timeout=3,env={"PATH":"/usr/bin:/bin"})
msgs += [{"role":"assistant","content":first.get("content"),"tool_calls":calls},{"role":"tool","tool_call_id":calls[0]["id"],"content":out}]
last=ask()
print(json.dumps({"live_tool_call":True,"bash_returned":out.strip(),"model_confirmed":"FREEASS_OK" in (last.get("content") or ""),"usage":usage,"seconds":durations}))

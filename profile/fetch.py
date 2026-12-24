#!/usr/bin/env python3
import json,os,urllib.request
tok=os.environ.get("GITHUB_TOKEN")
if not tok:
    print("No GITHUB_TOKEN, skipping fetch"); raise SystemExit(0)
q={"query":"query{viewer{login followers{totalCount} repositories(ownerAffiliations:OWNER,privacy:PUBLIC){totalCount nodes{stargazerCount languages(first:10){edges{size node{name}}}}}}}"}
req=urllib.request.Request("https://api.github.com/graphql",data=json.dumps(q).encode(),headers={"Authorization":f"Bearer {tok}","Content-Type":"application/json"})
d=json.load(urllib.request.urlopen(req))["data"]["viewer"]
langs={}
for r in d["repositories"]["nodes"]:
    for e in r["languages"]["edges"]: langs[e["node"]["name"]]=langs.get(e["node"]["name"],0)+e["size"]
tot=sum(langs.values()) or 1
out={"stats":{"repos":d["repositories"]["totalCount"],"stars":sum(r["stargazerCount"] for r in d["repositories"]["nodes"]),"followers":d["followers"]["totalCount"]},
"languages":[[k,round(v*100/tot)] for k,v in sorted(langs.items(),key=lambda x:-x[1])[:5]]}
os.makedirs("profile/data",exist_ok=True); json.dump(out,open("profile/data/github.json","w"))
print(out)

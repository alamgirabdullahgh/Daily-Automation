# ওয়ার্কস্পেস থেকে ওয়ার্কফ্লো চালিয়ে ফল (annotation) দেখা। TK = GitHub টোকেন (env)। ব্যবহার: bash youtube/runwf.sh file.yml '{inputs json}' [ref]
A=https://api.github.com/repos/alamgirabdullahgh/Daily-Automation; AU="Authorization: Bearer $TK"
last() { curl -s -H "$AU" "$A/actions/workflows/$1/runs?per_page=1" | python3 -c 'import json,sys;r=json.load(sys.stdin)["workflow_runs"];print(r[0]["id"] if r else 0)'; }
old=$(last $1); curl -s -o /dev/null -w 'dispatch %{http_code}\n' -X POST -H "$AU" -H "Content-Type: application/json" $A/actions/workflows/$1/dispatches -d "{\"ref\":\"${3:-main}\",\"inputs\":$2}"
for n in $(seq 1 35); do sleep 8; id=$(last $1); [ $id = $old ] && continue
  S=$(curl -s -H "$AU" $A/actions/runs/$id | python3 -c 'import json,sys;r=json.load(sys.stdin);print(r["status"],r["conclusion"])'); case "$S" in completed*) break;; esac; done
echo "run $id $S"
J=$(curl -s -H "$AU" $A/actions/runs/$id/jobs | python3 -c 'import json,sys;j=json.load(sys.stdin)["jobs"][0];print(j["id"]);[print("STEP FAIL",s["name"][:60],file=sys.stderr) for s in j["steps"] if s["conclusion"]=="failure"]')
curl -s -H "$AU" $A/check-runs/$J/annotations | python3 -c 'import json,sys;[print(a["annotation_level"],a["message"][:900]) for a in json.load(sys.stdin) if "Node" not in a["message"]]'

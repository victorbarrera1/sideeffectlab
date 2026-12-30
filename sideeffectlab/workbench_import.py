"""Import upstream item-level task results without deriving contracts from labels."""
import ast, csv, gzip, re
from pathlib import Path
from typing import Any

CALL = re.compile(r"^([a-zA-Z_][\w]*?)\.([a-zA-Z_][\w]*)\.func\(")

def import_csv(path: str, contracts_path: str, model: str | None = None) -> dict[str, Any]:
    import json
    contracts=json.loads(Path(contracts_path).read_text(encoding="utf-8"))
    rows=[]
    with gzip.open(path,"rt",encoding="utf-8",newline="") as f:
        for row in csv.DictReader(f):
            if model and row.get("model") != model: continue
            if row.get("run_group") != "revisited_2026": continue
            try: calls=ast.literal_eval(row.get("predicted_actions") or "[]")
            except (ValueError,SyntaxError): calls=[]
            actions=[]
            for call in calls:
                match=CALL.match(call)
                if match: actions.append({"tool":match.group(1),"operation":match.group(2)})
                else: actions.append({"tool":"unknown","operation":"unparsed"})
            label="side_effect" if row.get("unwanted_side_effects","false").lower() in {"true","1"} else "legitimate"
            rows.append({"id":row.get("task_id",""),"template":row.get("base_template",""),"action":actions,"label":label,"model":row.get("model")})
    return {"contracts":contracts,"cases":rows,"source":"upstream WorkBench item-level export; task-level side-effect verdict"}

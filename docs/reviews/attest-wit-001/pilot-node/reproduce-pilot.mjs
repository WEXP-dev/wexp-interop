// Original synthetic audit evaluator; no native protocol checks.
import { readFileSync } from "node:fs";
function appraise(c) {
 const o=c.observations, a=o.appraisal, i=o.invocation, h=o.authority, e=o.effect, v=o.coverage;
 const q1=a?.kind==="hypothetical_hardware"&&a.environment==="E1"&&a.tick===10;
 const q2=i?.operation==="O1"&&i.tick===20;
 const q3=h?.operation==="O1"&&h.tick===20&&h.decision==="allow";
 const q4=e?.operation==="O1"&&e.tick===30;
 const required=["authority:O1:20","effect:O1:30","invocation:O1:20"];
 const exact=(x,y)=>Array.isArray(x)&&x.length===y.length&&JSON.stringify([...x].sort())===JSON.stringify([...y].sort());
 const q5=q2&&q3&&q4&&v?.operation==="O1"&&v.start===20&&v.end===30&&exact(v.categories,["authority","effect","invocation"])&&v.completeness==="assumed_by_closed_model"&&exact(v.basis?.universe,required)&&exact(v.basis?.observed,required);
 return [q1,q2,q3,q4,q5].map(x=>x?"MODEL_SUPPORTED":"INSUFFICIENT");
}

const read = name => JSON.parse(readFileSync(new URL(name, import.meta.url), "utf8"));
const baseline = read("./SYNTHETIC-PILOT-BASELINE.json");
const mutations = read("./SYNTHETIC-MUTATION-BASELINE.json");
const actual = baseline.fixtures.map(c => ({id:c.id, actual:appraise(c)}));
const rows = actual.flatMap(c => {
 const expected=baseline.expectations.find(e=>e.id===c.id).expected;
 return c.actual.map((value,i)=>({id:c.id,task:i+1,actual:value,expected:expected[i],match:value===expected[i]}));
});
for(const c of mutations.cases){
 const actual=appraise(c.fixture)[c.assertion.task-1];
 rows.push({id:c.fixture.id,task:c.assertion.task,actual,expected:c.assertion.expected,match:actual===c.assertion.expected});
}
const passed=rows.filter(r=>r.match).length;
console.log(JSON.stringify({passed,total:rows.length,rows},null,2));
if(rows.length!==71||passed!==71)process.exitCode=1;

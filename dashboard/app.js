"use strict";
const el=id=>document.getElementById(id);
function card(parent,title,body){const a=document.createElement("article"),h=document.createElement("h3"),p=document.createElement("p");h.textContent=title;p.textContent=body;a.append(h,p);parent.append(a)}
function summary(m){return m.available?(Object.entries(m.counts).map(([k,v])=>k+": "+v).join(" | ")||"No records"):"Unavailable or not initialized"}
async function refresh(){el("refresh").disabled=true;try{
const r=await fetch("/api/status",{cache:"no-store",signal:AbortSignal.timeout(5000)});if(!r.ok)throw Error();const d=await r.json();
for(const id of ["overview","operations","characters","tasks"])el(id).replaceChildren();
card(el("overview"),"Specialists",String(d.characters.length));card(el("overview"),"Memory records",d.memory.available?String(d.memory.records):"Unavailable");card(el("overview"),"Integration candidates",String(d.system.integration_candidates)+" | enabled: "+d.system.registry_enabled);
for(const [key,title] of [["projects","OMEGA projects"],["missions","Specialist missions"],["workflow","LEGION workflow"],["scheduler","INFINITY schedules"],["improvement","PROMETHEUS reviews"],["integrations","NEXUS reviews"]])card(el("operations"),title,summary(d.metrics[key]));
card(el("operations"),"MNEMOSYNE backups",d.metrics.backups.manifest_count+" manifests found"+(d.metrics.backups.scan_truncated?" (partial scan)":"")+" | integrity not checked");
for(const c of d.characters)card(el("characters"),c.character,c.title+" | "+c.internal_id);
for(const t of d.tasks)card(el("tasks"),t.role,t.state+" | attempts: "+t.attempts);
if(!d.tasks.length)card(el("tasks"),"No tasks","Queue: "+d.queue);
el("status").textContent="Snapshot refreshed";el("readiness").textContent="External services are not verified.";
}catch{for(const id of ["overview","operations","characters","tasks"])el(id).replaceChildren();el("readiness").textContent="";el("status").textContent="Status unavailable"}finally{el("refresh").disabled=false}}
el("refresh").addEventListener("click",refresh);refresh();

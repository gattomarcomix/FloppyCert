const assert=require('node:assert/strict');
const fs=require('node:fs'),vm=require('node:vm');
const html=fs.readFileSync('monitor/index.html','utf8');
const start=html.indexOf('let leaderSnapshot='),end=html.indexOf('async function load()',start);
assert(start>=0&&end>start);
let now=1800000000000,reply,fail=false,calls=0;
const cards=['HUB','A','B','C'].map(node=>({dataset:{node},classes:new Set(),classList:{add(x){this.owner.classes.add(x)},remove(...xs){xs.forEach(x=>this.owner.classes.delete(x))}},querySelector(){return null}}));
cards.forEach(c=>c.classList.owner=c);
const status={};
const ctx=vm.createContext({Date:class extends Date{constructor(...a){super(...(a.length?a:[now]))}static now(){return now}},document:{hidden:false,addEventListener(){}},setInterval(){},setTimeout(){return 1},clearTimeout(){},AbortController,fetch:async()=>{calls++;if(fail)throw Error('offline');return {ok:true,json:async()=>reply}},$:id=>id==='nodes'?{children:cards}:status,add:()=>({})});
vm.runInContext(html.slice(start,end),ctx);
const active=()=>cards.filter(c=>c.classes.has('leader-active')).map(c=>c.dataset.node);
const refresh=()=>vm.runInContext('refreshLeadership()',ctx);
const render=()=>vm.runInContext('renderLeadership()',ctx);
function authority(node,epoch,ttl=900){return {anchor:'b8c0d400aa8190ac8376ee0c135246c5113b7b62',owner:'gattomarcomix/FloppyCert'+(node==='HUB'?'':'-'+node),epoch,until:now/1000+ttl}}
(async()=>{
 reply=authority('A',1);await refresh();assert.deepEqual(active(),['A']);
 await refresh();assert.equal(calls,1);
 now+=120000;reply=authority('C',2);await refresh();assert.deepEqual(active(),['C']);
 now+=120000;reply=authority('A',1);await refresh();assert.deepEqual(active(),[]);
 now+=120000;reply=authority('B',2);await refresh();assert.deepEqual(active(),[]);
 now+=120000;reply=authority('C',3,30);await refresh();assert.deepEqual(active(),['C']);
 now+=31000;render();assert.deepEqual(active(),[]);
 now+=120000;reply=authority('HUB',4);await refresh();assert.deepEqual(active(),['HUB']);
 now+=120000;fail=true;await refresh();assert.deepEqual(active(),[]);
 now+=120000;ctx.document.hidden=true;let before=calls;await refresh();assert.equal(calls,before);
 ctx.document.hidden=false;fail=false;reply=authority('B',5);await refresh();assert.deepEqual(active(),['B']);
 console.log('Leadership regression: 10 assertions PASS');
})().catch(e=>{console.error(e);process.exitCode=1});

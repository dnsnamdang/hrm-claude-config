import { register } from 'node:module'; import { pathToFileURL } from 'node:url'
register(pathToFileURL(process.argv[2] + '/loader.mjs').href)
const R='file:///D:/laragon/www/hrm/hrm-client/'
const { SUBSYSTEMS } = await import(R+'components/subsystems.js'); const hub = await import(R+'components/subsystem-menu/hub.js')
const rows=[]
for (const s of SUBSYSTEMS){ if(s.hidden||s.external) continue
 const g=hub.hubGroupsFor(s)||[]
 for(const x of g) for(const it of x.items){ const sc= it.subs? it.subs.flatMap(z=>z.screens): it.screens
   for(const c of sc){ const o=typeof c==='string'?{n:c}:c
     rows.push({sub:s.label,subKey:s.key,group:x.name,item:it.title,name:o.n,link:o.link||null,erp:o.erpPath||null,visible:hub.isScreenVisible(o,[],{},{}),codes:o.codes||null,isShow:o.isShow??null,groups:o.groups||null})}}
 for(const l of hub.hubNavLinksFor(s)) rows.push({sub:s.label,subKey:s.key,group:'(nút rail)',item:'',name:l.n,link:l.link,erp:null,visible:hub.isScreenVisible(l,[],{},{}),codes:l.codes||null,isShow:l.isShow??null,groups:null})
 rows.push({sub:s.label,subKey:s.key,group:'(Tổng quan)',item:'',name:'Tổng quan',link:s.home||`/${s.key}/dashboard`,erp:null,visible:true,codes:null,isShow:null,groups:null})
}
console.log(JSON.stringify(rows))

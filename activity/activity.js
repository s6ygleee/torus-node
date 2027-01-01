(() => {
'use strict';
const data=window.paperData, $=id=>document.getElementById(id);
if(!data){$('stamp').textContent='Statistics unavailable. Try the CSV.';return}
const day=d=>Date.parse(d+'T00:00:00Z')/86400000,date=n=>new Date(n*86400000).toISOString().slice(0,10);
const short=d=>d.slice(5).replace('-','/'),esc=v=>String(v??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const num=(n,d=1)=>n==null?'—':n.toLocaleString('en-US',{maximumFractionDigits:d});
const signed=n=>n==null?'—':(n>0?'+':'')+num(n),pct=n=>n==null?'—':signed(n)+'%';
const records={TN_Preprints:'Preprints.org',TN_Zenodo:'Zenodo · paper',TN_ZenodoPaper:'Zenodo · Lean archive',HP_Preprints:'Preprints.org',HP_ZenodoPaper:'Zenodo · paper',HP_ZenodoCode:'Zenodo · code',KO_Zenodo:'Zenodo',WE_Zenodo:'Zenodo'};
let paper='TN',source='TN_Preprints',panel='overview',speed=false,rangeDays=0,doi;
const sources=p=>Object.keys(records).filter(k=>k.startsWith(p+'_')),versions=s=>data.releases.filter(e=>e.stream===s),rangeStart=()=>rangeDays?day(data.today)-rangeDays+1:-Infinity;
const firstDay=()=>rangeDays?rangeStart():Math.min(...data.releases.map(e=>day(e.date)),...data.citations.map(c=>day(c.first)));
const table=(headers,rows)=>rows.length?'<div class="pa-table" tabindex="0"><table><thead><tr>'+headers.map(h=>'<th scope="col">'+h+'</th>').join('')+'</tr></thead><tbody>'+rows.map(row=>'<tr>'+row.map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>':'<p class="pa-note">No comparable observations yet.</p>';
const metric=(label,n,note)=>'<div>'+label+'<strong>'+n+'</strong><small>'+note+'</small></div>';
const refLink=e=>'<a href="https://doi.org/'+esc(e.doi)+'">'+esc(e.version)+'</a>';
const cite=p=>data.citations.filter(c=>c.paper===p);
function span(s){
 const pts=data.points[s].filter(p=>day(p.d)>=rangeStart()),b=pts.at(-1);
 const a=pts.find(p=>!s.includes('Zenodo')||(p.q==='direct')===(b.q==='direct'));
 if(!a||a===b)return null;
 return {dates:a.d+' → '+b.d,days:day(b.d)-day(a.d),v:b.v-a.v,n:b.n-a.n,vr:a.v?(b.v-a.v)*100/a.v:null,nr:a.n?(b.n-a.n)*100/a.n:null}
}
function bars(values,from,to,label){
 const width=chartMobile()?350:980,step=(width-55)/(to-from+1),w=Math.min(25,step*.72);
 const peak=Math.max(1,...Object.values(values));
 let svg='<svg role="img" aria-label="'+label+'" viewBox="0 0 '+width+' 128"><path d="M24 94H'+(width-24)+'" stroke="#405471"/>';
 const ticks=new Set([0,1,2,3,4].map(i=>Math.round(from+i*(to-from)/4)));
 for(let i=from;i<=to;i++){
  const d=date(i),v=values[d],x=27+step*(i-from+.5);
  if(v!=null){const h=Math.max(2,70*v/peak);
   svg+='<rect fill="#69d4d0" rx="2" x="'+(x-w/2)+'" y="'+(94-h)+'" width="'+w+'" height="'+h+'"><title>'+d+' · '+v+'</title></rect>';
   if(v&&step>10)svg+='<text text-anchor="middle" x="'+x+'" y="'+(88-h)+'">'+v+'</text>'
  }
  if(ticks.has(i))svg+='<text text-anchor="middle" x="'+x+'" y="116">'+short(d)+'</text>'
 }
 return svg+'</svg>'
}
function citations(){
 const all=cite(paper),own=all.filter(c=>c.own).length,series={};
 for(const c of all)if(day(c.first)>=firstDay())series[c.first]=(series[c.first]||0)+1;
 $('refs').innerHTML='<h2>Indexed citations</h2><p class="pa-note">Daily discoveries · '+firstLabel()+' · all records of this paper</p>'+bars(series,firstDay(),day(data.today),'New citations by discovery date')+
 '<p class="pa-note">The initial scan on 2 January 2027 includes earlier publications. Empty dates may have no scan.</p>'+
 (all.length?'<details open><summary>'+all.length+(all.length===1?' citing work':' citing works')+' · '+own+' self · '+(all.length-own)+' unclassified</summary><ol>'+all.map(c=>'<li><a href="'+esc(c.url)+'">'+esc(c.title)+'</a><small>'+esc(c.authors)+' · '+esc(c.venue)+' · '+(c.own?'Self-citation':'Unclassified')+'</small><small>Published '+esc(c.published||'—')+' · First seen '+c.first+' · <a href="'+esc(c.record)+'">OpenAlex record</a></small></li>').join('')+'</ol></details>':'<p>No indexed citations recorded yet.</p>')
}
const firstLabel=()=>rangeDays?'last '+rangeDays+' days':'all time';
function revision(){
 const own=versions(source),e=own.find(a=>a.doi===doi),w=data.windows.filter(q=>q.doi===doi&&q.day<=data.today),m=data.matched.filter(q=>q.doi===doi);
 $('edition').innerHTML=own.map(q=>'<option value="'+esc(q.doi)+'">'+q.date+' · '+esc(q.version)+'</option>').join('');$('edition').value=doi;
 $('revision').innerHTML='<p>'+refLink(e)+' · '+e.date+' · '+records[source]+'</p><h3>Observed change from release day</h3><p class="pa-note">Rates require observations on both endpoints. † A subsequent release falls within the period.</p>'+
 table(['Days since release','Date','Views','Downloads','View growth','Download growth'],w.map(q=>['D+'+q.horizon+(q.next_release?' †':''),q.day,num(q.at_views),num(q.at_downloads),pct(q.views_pct),pct(q.downloads_pct)]))+
 '<h3>Before and after revision</h3><p class="pa-note">Equal-length windows with endpoints within three days of the revision. These differences do not establish causation.</p>'+
 table(['Days','Before','After','Views gained','Change','Downloads gained','Change'],m.map(q=>[q.days,short(q.pre_start)+' – '+short(q.pre_end),short(q.post_start)+' – '+short(q.post_end),q.before_views+' → '+q.after_views,pct(q.views_pct),q.before_downloads+' → '+q.after_downloads,pct(q.downloads_pct)]))+
 '<h3>Activity between versions</h3>'+table(['Version','Observed dates','Views / day','Downloads / day'],own.map(q=>{const a=data.segments.find(r=>r.doi===q.doi);return [refLink(q),a?.days?a.start+' → '+a.end:'—',num(a?.views_day,2),num(a?.downloads_day,2)]}))
}
function compare(){
 $('compare').innerHTML='<h2>Readership across papers</h2><p class="pa-note">First and last comparable observations in the selected range. Rates account for different time spans.</p>'+table(['Paper','Source','Observed dates','Views gained','Downloads gained','Views / day','Downloads / day'],Object.entries(data.papers).map(([k,n])=>{const s=sources(k)[0],a=span(s);return [n,records[s],a?.dates||'—',signed(a?.v),signed(a?.n),a?num(a.v/a.days,2):'—',a?num(a.n/a.days,2):'—']}))+
 '<h3>At the same age</h3><p class="pa-note">Cumulative views / downloads since first publication per platform, independent of the selected range. † Includes a revision.</p>'+table(['Paper','Source','Release','D+1','D+3','D+7','D+14','D+30','D+60'],Object.keys(records).filter(s=>versions(s)[0].kind==='paper').map(s=>{const e=versions(s)[0];return [data.papers[e.paper||s.split('_')[0]],records[s],e.date,...[1,3,7,14,30,60].map(h=>{const a=data.windows.find(w=>w.doi===e.doi&&w.horizon===h);return a?.at_views!=null?a.at_views+' / '+a.at_downloads+(a.next_release?' †':''):'—'})]}))
}
function mentions(){
 const items=data.social.filter(x=>x.paper===paper),end=day(data.today),map=new Map(items.map(a=>[a.day,a])),last=map.get(data.today);
 const fortnight=Array.from({length:14},(_,i)=>map.get(date(end-13+i))),recent=fortnight.slice(7).filter(a=>a?.new_posts!=null);
 const sum=arr=>arr.reduce((n,a)=>n+a.new_posts,0),complete=fortnight.every(a=>a?.checked.length&&a.checked.join()===last?.checked.join()&&a.new_posts!=null);
 const prev=complete?sum(fortnight.slice(0,7)):0;
 const vals=Object.fromEntries(items.filter(a=>day(a.day)>=end-13&&a.new_posts!==null).map(a=>[a.day,a.new_posts]));
 $('social').innerHTML='<h2>'+data.papers[paper]+' · Public mentions</h2><p>Reviewed external posts only. Author posts and unverified matches are excluded.</p><div class="pa-kpis">'+metric('New posts · 7 days',recent.length?sum(recent):'—',recent.length+' of 7 days observed')+metric('New accounts today',num(last?.accounts),'Distinct accounts per platform')+metric('Weekly change',complete?(prev?pct((sum(recent)-prev)*100/prev):signed(sum(recent))+' posts'):'—','Needs 14 days of consistent coverage')+'</div><h3>New external posts · 14 days</h3>'+bars(vals,end-13,end,'Daily external posts')+
 '<p class="pa-note">A blank date means no coverage. A zero means no new verified mentions in the sources searched. Counts do not measure total reach.</p><h3>Reactions</h3>'+table(['Metric','Observed total','One-day change'],['likes','shares','quotes','replies','impressions'].map(k=>[k[0].toUpperCase()+k.slice(1),num(last?.[k]),signed(last?.[k+'_change'])]))+
 '<p class="pa-note">Only posts measured on both days contribute to daily changes. Missing counts are unavailable.</p><h3>Search coverage · '+data.today+'</h3>'+table(['Source','Search status'],Object.entries(data.sources).map(([k,v])=>[v,last?.checked.includes(k)?'Complete':'Partial or unavailable']))
}


function chartMobile(){return matchMedia('(max-width: 680px)').matches}
function chart(points,editions,event){
 const first=rangeStart();
 for(const el of document.querySelectorAll('[data-days]')){
  const active=Number(el.dataset.days)===rangeDays;el.classList.toggle('active',active);el.setAttribute('aria-pressed',active)
 }
 $('speed').setAttribute('aria-pressed',speed);$('total').setAttribute('aria-pressed',!speed);
 points=points.filter(a=>day(a.d)>=first);editions=editions.filter(a=>day(a.date)>=first);
 const width=chartMobile()?Math.max(340,document.documentElement.clientWidth-48):1000;let min=rangeDays?first:Math.min(...points.map(a=>day(a.d)),...editions.map(a=>day(a.date))),max=Math.max(day(data.today),min+1),x=d=>53+(width-106)*(day(d)-min)/(max-min);
 let lines=Array(4).fill(-1e3),marks=editions.map(e=>{let pos=x(e.date),i=lines.findIndex(n=>pos-n>100);if(i<0){i=lines.length;lines.push(pos)}lines[i]=pos;return [e,i,pos]});
 let top=32+27*Math.max(0,...marks.map(a=>a[1])),base=top+230;
 let parts=speed?data.intervals.filter(r=>r.stream===source&&day(r.start)>=first).map(r=>({d:r.end,start:r.start,v:r.views_day,n:r.downloads_day,q:r.days+' days'})):points;
 let vs=parts.flatMap(a=>[a.v,a.n]),hi=Math.max(4,Math.ceil(Math.max(1,...vs)/4)*4),lo=rangeDays&&!speed&&parts.length>1?Math.max(0,Math.floor((Math.min(...vs)-Math.max(2,(hi-Math.min(...vs))*.12))/4)*4):Math.min(0,...vs),y=v=>base-225*(v-lo)/(hi-lo);
 let svg='<svg viewBox="0 0 '+width+' '+(base+40)+'" aria-label="Release dates, views and downloads">';
 for(let i=0;i<=4;i++){let v=lo+(hi-lo)*i/4;svg+='<path d="M58 '+y(v)+'H'+(width-53)+'" stroke="#25394e"/><text x="47" y="'+(y(v)+4)+'" text-anchor="end">'+num(v)+'</text>'}
 let ticks=Math.min(chartMobile()?4:7,max-min);for(let i=0;i<=ticks;i++){let d=date(min+Math.round(i*(max-min)/ticks));svg+='<text x="'+x(d)+'" y="'+(base+23)+'" text-anchor="middle">'+short(d)+'</text>'}
 for(let [e,i,pos] of marks){
 let active=e.doi===event.doi,cy=14+i*27;
 svg+='<g class="mark" tabindex="0" role="button" data-key="'+esc(e.doi)+'"><path d="M'+pos+' '+(cy+10)+'V'+base+'" stroke="'+(active?'#ba781f':'#cca26b')+'" stroke-width="'+(active?2:1)+'" stroke-dasharray="4 4"/><rect x="'+(pos-48)+'" y="'+(cy-12)+'" width="96" height="24" rx="5" fill="'+(active?'#ffda91':'#fff2d7')+'"/><text text-anchor="middle" x="'+pos+'" y="'+(cy+5)+'">'+short(e.date)+' '+esc(e.version)+'</text></g>'}
 for(let [key,c] of [['v','#69d4d0'],['n','#b9afe7']]){
 let prev=null;
 parts.forEach((a,i)=>{
 let xx=x(a.d),yy=y(a[key]);
 if(speed){let w=xx-x(a.start);svg+='<rect x="'+(x(a.start)+(key=='v'?0:w/2))+'" y="'+Math.min(yy,y(0))+'" width="'+(w*.46)+'" height="'+Math.abs(yy-y(0))+'" fill="'+c+'" opacity=".68"/>'}
 else if(prev&&(!source.includes('Zenodo')||(prev.q==='direct')===(a.q==='direct')))svg+='<path d="M'+x(prev.d)+' '+y(prev[key])+' L'+xx+' '+yy+'" stroke="'+c+'" stroke-width="2.5" stroke-dasharray="'+(day(a.d)-day(prev.d)>1?'4 5':'none')+'"/>';
 svg+='<circle data-index="'+i+'" tabindex="0" cx="'+xx+'" cy="'+yy+'" r="4" fill="'+c+'"><title>'+a.d+' · '+num(a[key])+'</title></circle>';prev=a
 })}
 if(rangeDays&&lo>0)$('plot').setAttribute('aria-label','Axis starts at '+lo);
 if(!parts.length)svg+='<text text-anchor="middle" x="50%" y="'+(top+120)+'">'+(speed?'Two observations needed for daily pace.':'No observations in this period.')+'</text>';
 $('plot').innerHTML=svg+'</svg>';
 for(let el of $('plot').querySelectorAll('.mark')){el.onclick=()=>{doi=el.dataset.key;$('goDetail').click()};el.onkeydown=e=>{if(e.key==='Enter'||e.key===' ')el.onclick()}}
 const show=a=>$('point').textContent=a?(lo>0?'Axis starts at '+num(lo)+' · ':'')+(speed?a.start+' → ':'')+a.d+'  ·  '+(speed?'Daily average · ':'')+'Views '+num(a.v,2)+'  /  Downloads '+num(a.n,2)+(speed?'':'  ·  '+({reported:'Reported',direct:'Direct',page_crawl_date:'Page crawl'}[a.q]||a.q)):'';
 const graph=$('plot').querySelector('svg');
 const dots=[...graph.querySelectorAll('[data-index]')];
 const guide=document.createElementNS('http://www.w3.org/2000/svg','path');
 guide.setAttribute('stroke','#63868b');guide.setAttribute('stroke-dasharray','2 4');guide.style.pointerEvents='none';graph.prepend(guide);
 function inspect(i){
  const a=parts[i];if(!a)return;
  show(a);
  guide.setAttribute('d','M'+x(a.d)+' '+top+'V'+base);
  for(const dot of dots){const active=Number(dot.dataset.index)===i;dot.classList.toggle('hi',active);dot.setAttribute('r',active?6:chartMobile()?3:4)}
 }
 for(const dot of dots)dot.onfocus=()=>inspect(Number(dot.dataset.index));
 function locate(ev){
  if(!parts.length||ev.target.closest('.mark'))return;
  const rect=graph.getBoundingClientRect(),xx=(ev.clientX-rect.left)*width/rect.width;
  let i=0;
  for(let j=1;j<parts.length;j++)if(Math.abs(xx-x(parts[j].d))<Math.abs(xx-x(parts[i].d)))i=j;
  inspect(i)
 }
 graph.onpointerdown=locate;graph.onpointermove=locate;
 graph.onpointerleave=ev=>{if(ev.pointerType==='mouse')inspect(parts.length-1)};
 if(parts.length)inspect(parts.length-1);else $('point').textContent='Select All time for earlier observations.';
 if(!parts.length&&!rangeDays)$('point').textContent='Two comparable dates are needed.';

}

function choose(p,s,id){
 paper=p;source=s||sources(p)[0];doi=id||versions(source).at(-1).doi;
 $('source').innerHTML=sources(p).map(k=>'<option value="'+k+'">'+records[k]+'</option>').join('');$('source').value=source;
 if(panel==='history'||panel==='compare')panel='overview';
 paint()
}
function paint(){
 $('papers').innerHTML=Object.entries(data.papers).map(([k,n])=>{
  const s=k===paper?source:sources(k)[0],last=data.points[s].at(-1);
  return '<button data-paper="'+k+'" aria-pressed="'+(k===paper)+'"><strong>'+n+'</strong><small>'+records[s]+' · '+short(last.d)+'</small><span><b>'+num(last.v)+'</b> views · <b>'+num(last.n)+'</b> downloads<br><b>'+cite(k).length+'</b> '+(cite(k).length===1?'citation':'citations')+'</span></button>'
 }).join('');
 for(const el of $('papers').children)el.onclick=()=>choose(el.dataset.paper,el.dataset.paper===paper?source:null);
 for(const el of $('tabs').children){
  const active=el.dataset.panel===panel;el.setAttribute('aria-pressed',active);$(el.dataset.panel).hidden=!active;
 }
 $('record').hidden=!['overview','versions'].includes(panel);
 $('rangeBox').hidden=!['overview','compare'].includes(panel);
 document.querySelectorAll('[data-days]').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.days===rangeDays));
 const ed=versions(source),e=ed.find(q=>q.doi===doi),pts=data.points[source],last=pts.at(-1),a=span(source);
 $('name').textContent=data.papers[paper];
 $('dates').textContent='First posted '+ed[0].date+' · Latest release '+ed.at(-1).date+' · Last observation '+last.d;
 $('period').textContent=panel==='compare'?'Comparison period':a?'Change · '+a.dates+' ('+a.days+' days)':'No comparable pair in this period';
 if(panel==='compare')return compare();
 if(panel==='versions')return revision();
 if(panel==='social')return mentions();
 if(panel==='history'){
  $('history').innerHTML='<h2>Release history</h2><p class="pa-note">Dates as listed by each platform. Counts refer to individual Zenodo versions. Select a date to locate the release on the chart.</p>'+table(['Posted','Paper','Record','DOI','Created (KST)','Views','Downloads'],[...data.releases].reverse().map((r,i)=>['<button data-event="'+i+'">'+r.date+'</button>',data.papers[r.stream.split('_')[0]],records[r.stream],refLink(r),r.created||'—',num(r.views),num(r.downloads)]));
  $('history').querySelectorAll('[data-event]').forEach(el=>el.onclick=()=>{const r=data.releases.at(-1-Number(el.dataset.event));rangeDays=0;speed=false;choose(r.stream.split('_')[0],r.stream,r.doi);$('pa-body').scrollIntoView()});return
 }
 const gain=(n,r)=>a?signed(n)+(r==null?'':' ('+pct(r)+')'):'Change unavailable';
 const refs=cite(paper),own=refs.filter(r=>r.own).length;
 $('summary').innerHTML=metric('Total views',num(last.v),gain(a?.v,a?.vr))+metric('Total downloads',num(last.n),gain(a?.n,a?.nr))+metric('Citations',refs.length,own+' self · '+(refs.length-own)+' unclassified');
 chart(pts,ed,e);
 const seg=data.segments.find(q=>q.doi===doi);
 $('insight').textContent=e.version+' · '+(seg?.days?seg.start+' → '+seg.end+'  ·  '+signed(seg.views)+' views, '+signed(seg.downloads)+' downloads':'Waiting for comparable observations within this version.');
 citations()
}
function switchPanel(name){panel=name;paint()}
$('source').onchange=ev=>choose(paper,ev.target.value);
$('edition').onchange=ev=>{doi=ev.target.value;paint()};
$('goDetail').onclick=()=>{switchPanel('versions');$('pa-body').scrollIntoView()};
$('total').onclick=()=>{speed=false;paint()};$('speed').onclick=()=>{speed=true;paint()};
for(const b of $('tabs').children)b.onclick=()=>switchPanel(b.dataset.panel);
for(const b of document.querySelectorAll('[data-days]'))b.onclick=()=>{rangeDays=+b.dataset.days;paint()};
$('stamp').textContent='Through '+data.today+' · KST';
let timer;window.addEventListener('resize',()=>{clearTimeout(timer);timer=setTimeout(paint,160)});
choose('TN');
})();

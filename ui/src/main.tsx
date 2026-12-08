import React,{useEffect,useMemo,useRef,useState} from 'react';
import {createRoot} from 'react-dom/client';
import * as echarts from 'echarts';
import {BookOpen,Activity,Box,ChartNoAxesCombined,CheckCircle2,ChevronRight,Circle,GitBranch,LayoutDashboard,Network,Search,Server,Terminal,TriangleAlert} from 'lucide-react';
import {devices,services,events,samples,ranges,referenceTime,formatTime,type Range,type Metric} from './model';
import './style.css';

type Page='Overview'|'Devices'|'Services'|'Telemetry'|'Provisioning'|'Documentation';
const nav=[{name:'Overview',icon:LayoutDashboard},{name:'Devices',icon:Network},{name:'Services',icon:Box},{name:'Telemetry',icon:Activity},{name:'Provisioning',icon:GitBranch},{name:'Documentation',icon:BookOpen}] as const;
function Status({state}:{state:string}){return <span className={'status '+state}><span/> {state}</span>}
function MetricChart({range,device,selected,overlay}:{range:Range;device:string;selected:Metric[];overlay:boolean}){
 const ref=useRef<HTMLDivElement>(null),instance=useRef<echarts.ECharts|null>(null);
 const data=useMemo(()=>samples(range,device),[range,device]);
 useEffect(()=>{
  if(!ref.current)return;
  const chart=echarts.init(ref.current);instance.current=chart;
  const observer=new ResizeObserver(()=>chart.resize());observer.observe(ref.current);
  return ()=>{observer.disconnect();chart.dispose();instance.current=null};
 },[]);
 useEffect(()=>{
  const colors={rx:'#56b9f1',tx:'#38cba1',cpu:'#d5a5fa'};
  const names={rx:'RX Mbps',tx:'TX Mbps',cpu:'CPU %'};
  const mark=overlay?events.filter(e=>e.time>=referenceTime-ranges[range]*60000&&device==='r1').map(e=>({xAxis:e.time,name:e.kind})): [];
  instance.current?.setOption({
   animation:false,backgroundColor:'transparent',color:selected.map(m=>colors[m]),textStyle:{color:'#a9b5c3'},
   tooltip:{trigger:'axis',axisPointer:{type:'cross'}},legend:{top:0,textStyle:{color:'#a9b5c3'}},
   grid:{left:55,right:53,top:40,bottom:72},
   xAxis:{type:'time',min:referenceTime-ranges[range]*60000,max:referenceTime,axisLabel:{color:'#a9b5c3'},splitLine:{show:false}},
   yAxis:[{type:'value',name:'Mbps',min:0,splitLine:{lineStyle:{color:'#29313b'}}},{type:'value',name:'%',min:0,max:100,splitLine:{show:false}}],
   dataZoom:[{type:'inside'},{type:'slider',bottom:10,height:22,borderColor:'#394451',textStyle:{color:'#a9b5c3'}}],
   series:selected.map((m,i)=>({name:names[m],type:'line',showSymbol:false,yAxisIndex:m==='cpu'?1:0,data:data.map(s=>[s.time,s[m]]),lineStyle:{width:1.6},...(i===0&&mark.length?{markLine:{symbol:'none',lineStyle:{color:'#e4ae53',type:'dashed'},label:{formatter:'{b}',color:'#e4ae53'},data:mark}}:{})}))
  },{notMerge:true});
 },[data,selected,overlay,range,device]);
 return <div ref={ref} className="chart" role="img" aria-label="Simulated device traffic and CPU time series"/>;
}
function Telemetry(){
 const [range,setRange]=useState<Range>('1h'),[device,setDevice]=useState('r1'),[selected,setSelected]=useState<Metric[]>(['rx','tx']),[overlay,setOverlay]=useState(true);
 function download(){
  const csv=['timestamp,rx_mbps,tx_mbps,cpu_percent',...samples(range,device).map(s=>[new Date(s.time).toISOString(),s.rx,s.tx,s.cpu].join(','))].join('\n');
  const url=URL.createObjectURL(new Blob([csv],{type:'text/csv'}));const a=document.createElement('a');a.href=url;a.download='devlab-demo-telemetry.csv';a.click();URL.revokeObjectURL(url);
 }
 return <section className="panel"><div className="panelhead"><div><h2>Interface telemetry</h2><p>Historical fixture · UTC · zoom and inspect samples</p></div><button onClick={download}>Export CSV</button></div><div className="controls">
 <select aria-label="Device" value={device} onChange={e=>setDevice(e.target.value)}>{devices.filter(d=>d.state==='reachable').map(d=><option key={d.id} value={d.id}>{d.name}</option>)}</select>
 <div className="segments">{(Object.keys(ranges) as Range[]).map(r=><button key={r} className={range===r?'active':''} onClick={()=>setRange(r)}>{r}</button>)}</div>
 </div><div className="controls">{(['rx','tx','cpu'] as Metric[]).map(m=><label key={m}><input type="checkbox" checked={selected.includes(m)} onChange={()=>setSelected(old=>old.includes(m)?old.filter(x=>x!==m):[...old,m])}/>{m.toUpperCase()}</label>)}<label><input type="checkbox" checked={overlay} onChange={e=>setOverlay(e.target.checked)}/> Events</label></div><MetricChart {...{range,device,selected,overlay}}/></section>
}
function Devices(){const [query,setQuery]=useState('');return <section className="panel"><div className="panelhead"><div><h2>Device inventory</h2><p>Example records, not discovered devices</p></div><div className="search"><Search size={16}/><input aria-label="Search devices" placeholder="Search inventory" value={query} onChange={e=>setQuery(e.target.value)}/></div></div><div className="tablewrap"><table><thead><tr><th>Device</th><th>Platform</th><th>Management IP</th><th>State</th></tr></thead><tbody>{devices.filter(d=>Object.values(d).join(' ').toLowerCase().includes(query.toLowerCase())).map(d=><tr key={d.id}><td><Server size={15}/> {d.name}</td><td>{d.platform}</td><td className="mono">{d.address}</td><td><Status state={d.state}/></td></tr>)}</tbody></table></div></section>}
function Services(){return <section className="panel"><div className="panelhead"><div><h2>Infrastructure services</h2><p>Independent Podman workloads · example states</p></div></div><div className="tablewrap"><table><thead><tr><th>Pod</th><th>Technology</th><th>Port</th><th>State</th></tr></thead><tbody>{services.map(s=><tr key={s.name}><td><Box size={15}/> {s.name}</td><td>{s.technology}</td><td className="mono">{s.port}</td><td><Status state={s.state}/></td></tr>)}</tbody></table></div></section>}
function Provisioning(){return <section className="panel"><div className="panelhead"><div><h2>Day-0 provisioning</h2><p>Reconstructed lab scenario · read only</p></div><Status state="failed"/></div><div className="timeline">{events.map(e=><div key={e.kind} className="event"><div className={'eventicon '+e.state}>{e.state==='passed'?<CheckCircle2 size={18}/>:e.state==='failed'?<TriangleAlert size={18}/>:<Circle size={18}/>}</div><div><strong>{e.kind}</strong><p>{e.message}</p><small>{e.device}</small></div><time>{formatTime(e.time)}</time></div>)}</div><div className="notice">HTTP bootstrap transfer remains unresolved. DHCP and Option 67 are not evidence of Python execution.</div></section>}
function App(){
 const [page,setPage]=useState<Page>('Overview');
 const [theme,setTheme]=useState<'dark'|'light'>(()=>localStorage.getItem('devlab-theme')==='light'?'light':'dark');
 useEffect(()=>{document.documentElement.dataset.theme=theme;localStorage.setItem('devlab-theme',theme)},[theme]);
 return <div className="shell"><aside><div className="brand"><div className="logo"><Terminal size={20}/></div><div>DEVLAB<small>CONTROL PLANE / 01</small></div></div><div className="navlabel">WORKSPACE</div><nav>{nav.map(n=><button key={n.name} className={page===n.name?'selected':''} aria-current={page===n.name?'page':undefined} onClick={()=>setPage(n.name)}><n.icon size={17}/>{n.name}<ChevronRight size={13} className="chevron"/></button>)}</nav><div className="sidebarfoot"><span className="demodot"/> Fixture data source<br/><small>No live backend connected</small></div></aside><main><header><div className="crumb">Workspace <ChevronRight size={14}/> {page}</div><div className="headeractions"><span className="demobadge">DEMO DATA</span><button onClick={()=>setTheme(theme==='dark'?'light':'dark')}>{theme==='dark'?'Light':'Dark'} theme</button></div></header><div className="content"><div className="heading"><div><div className="eyebrow">INFRASTRUCTURE / {page.toUpperCase()}</div><h1>{page==='Overview'?'Infrastructure overview':page}</h1><p>Network automation, provisioning and observability.</p></div><ChartNoAxesCombined size={28}/></div>
 {page==='Overview'&&<><div className="kpis">{[{title:'Devices',value:devices.length,sub:'Example inventory'},{title:'Reachable',value:devices.filter(x=>x.state==='reachable').length,sub:'Fixture status'},{title:'Services',value:services.filter(x=>x.state==='running').length,sub:'Example running pods'},{title:'Provisioning errors',value:events.filter(x=>x.state==='failed').length,sub:'Reconstructed scenario'}].map(k=><div className="kpi" key={k.title}><small>{k.title}</small><strong>{String(k.value).padStart(2,'0')}</strong><span>{k.sub}</span></div>)}</div><Telemetry/><div className="split"><Services/><Provisioning/></div></>}
 {page==='Telemetry'&&<Telemetry/>}{page==='Devices'&&<Devices/>}{page==='Services'&&<Services/>}{page==='Provisioning'&&<Provisioning/>}{page==='Documentation'&&<section className="panel docs-panel"><div className="panelhead"><div><h2>Project handbook</h2><p>Bundled, offline-capable public documentation</p></div><a href={import.meta.env.BASE_URL+'handbook/index.html'} target="_blank" rel="noopener noreferrer">Open standalone</a></div><iframe title="DevLab project handbook" src={import.meta.env.BASE_URL+'handbook/index.html'} sandbox="allow-scripts allow-popups allow-popups-to-escape-sandbox"/></section>}
 <footer>DEVLAB / v0.1.0 · SIMULATED DATA · READ ONLY</footer></div></main></div>
}
createRoot(document.getElementById('root')!).render(<React.StrictMode><App/></React.StrictMode>);

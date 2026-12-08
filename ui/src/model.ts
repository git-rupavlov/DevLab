export type Range = '15m' | '1h' | '24h' | '7d';
export type Metric = 'rx' | 'tx' | 'cpu';
export type Device = {id:string; name:string; platform:string; state:'reachable'|'pending'; address:string};
export type Service = {name:string; technology:string; port:string; state:'running'|'planned'};
export const devices:Device[] = [
 {id:'r1',name:'lab-c8k-01',platform:'Catalyst 8000V',state:'reachable',address:'192.0.2.11'},
 {id:'h1',name:'lab-linux-01',platform:'AlmaLinux',state:'reachable',address:'192.0.2.5'},
 {id:'r2',name:'lab-c8k-02',platform:'Catalyst 8000V',state:'pending',address:'—'}
];
export const services:Service[] = [
 {name:'kvm-dhcp-pod',technology:'Kea DHCPv4',port:'UDP 67',state:'running'},
 {name:'kvm-ztp-pod',technology:'Nginx',port:'TCP 8080',state:'running'},
 {name:'kvm-api-pod',technology:'FastAPI',port:'TBD',state:'planned'},
 {name:'kvm-tsdb-pod',technology:'VictoriaMetrics',port:'TBD',state:'planned'}
];
export const ranges:Record<Range,number>={'15m':15,'1h':60,'24h':1440,'7d':10080};
export const referenceTime=Date.UTC(2026,11,6,14,30);
export const events=[
 {time:referenceTime-12*60000,device:'lab-c8k-01',kind:'DHCP',message:'Address assigned',state:'passed'},
 {time:referenceTime-10*60000,device:'lab-c8k-01',kind:'ZTP',message:'Option 67 discovered',state:'passed'},
 {time:referenceTime-9*60000,device:'lab-c8k-01',kind:'HTTP',message:'Bootstrap transfer failed',state:'failed'},
 {time:referenceTime-8*60000,device:'lab-c8k-01',kind:'Python',message:'Execution not reached',state:'pending'}
] as const;
export type Sample={time:number;rx:number;tx:number;cpu:number};
export function samples(range:Range,device:string):Sample[]{
 const minutes=ranges[range],step=Math.max(1,Math.ceil(minutes/240)),count=Math.floor(minutes/step);
 const seed=device==='h1'?5:1;
 return Array.from({length:count+1},(_,i)=>{
 const time=referenceTime-(count-i)*step*60000,t=time/60000;
 const wave=Math.sin(t*.13+seed),spike=Math.exp(-Math.pow((time-(referenceTime-9*60000))/360000,2));
 return {time,rx:Math.round(35+12*wave+5*Math.sin(t*.77)+28*spike),tx:Math.round(17+6*wave+3*Math.cos(t*.48)),cpu:Math.round(20+8*wave+35*spike)};
 });
}
export const formatTime=(time:number)=>new Date(time).toISOString().slice(11,16)+' UTC';

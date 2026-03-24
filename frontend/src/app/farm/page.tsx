'use client';
import { useAppStore } from '@/stores/appStore';
import { t as tr } from '@/i18n/translations';
import { useState, useEffect } from 'react';
import Link from 'next/link';
import { api, api2 } from '@/lib/api';

export default function FarmPage(){
  const { language } = useAppStore();
  const[farms,setFarms]=useState<any[]>([]);const[tab,setTab]=useState('list');const[sel,setSel]=useState<string>('');const[twin,setTwin]=useState<any>(null);const[pnl,setPnl]=useState<any>(null);
  const[form,setForm]=useState({name:'My Farm',state:'telangana',district:'warangal',area_acres:5,crops:'cotton',soil_type:'black_cotton',irrigation:'rainfed'});
  const load=()=>{api.listFarms().then(r=>{const d=r.data;if(Array.isArray(d))setFarms(d);else setFarms([])})};
  useEffect(()=>{load()},[]);
  const create=async()=>{await api.createFarm({...form,crops:[form.crops],area_hectares:form.area_acres*0.4047});load();setTab('list')};
  const loadTwin=(id:string)=>{setSel(id);api2.farmTwin(id).then(r=>setTwin(r.data));api2.pnl(id).then(r=>setPnl(r.data))};
  return(<div className="min-h-screen bg-gray-950 p-6 max-w-5xl mx-auto">
    <div className="flex items-center gap-3 mb-6"><Link href="/" className="text-gray-500 hover:text-white text-lg">←</Link><h1 className="text-xl font-bold text-white">🏡 {tr('farm_title',language)}</h1></div>
    <div className="flex gap-2 mb-6">{[['list','My Farms'],['create','Add Farm'],['twin','Farm Twin']].map(([k,l])=><button key={k} onClick={()=>setTab(k)} className={'px-4 py-2 rounded-lg text-sm '+(tab===k?'bg-green-600 text-white':'bg-gray-800 text-gray-300 border border-gray-700')}>{l}</button>)}</div>
    
    {tab==='list'&&<div>{farms.length===0?<div className="bg-gray-900 border border-gray-800 rounded-xl p-10 text-center"><div className="text-3xl mb-3">🌾</div><div className="text-gray-400">No farms yet. Add your first farm!</div><button onClick={()=>setTab('create')} className="mt-4 bg-green-600 text-white px-6 py-2 rounded-lg">+ Add Farm</button></div>
    :<div className="grid md:grid-cols-2 gap-4">{farms.map((f:any)=><div key={f.id} className="bg-gray-900 border border-gray-800 rounded-xl p-5 cursor-pointer hover:border-green-500/30" onClick={()=>{loadTwin(f.id);setTab('twin')}}>
      <h3 className="font-semibold text-white text-lg">{f.name||'Farm'}</h3>
      <div className="text-xs text-gray-400 mt-1">{f.state} · {f.district} · {f.area_acres||f.area_hectares} {f.area_acres?'acres':'ha'}</div>
      <div className="text-xs text-gray-500 mt-1">Crops: {f.current_crops?.join(', ')||f.crops?.join(', ')||'—'}</div>
      <div className="text-xs text-gray-500">Soil: {f.soil_type} · Irrigation: {f.irrigation_type||f.irrigation||'—'}</div>
      <div className="text-xs text-green-400 mt-2">Click to view Farm Twin →</div>
    </div>)}</div>}</div>}

    {tab==='create'&&<div className="bg-gray-900 border border-gray-800 rounded-xl p-6 max-w-lg space-y-3">
      <input className="w-full bg-gray-800 border border-gray-700 rounded-lg p-2 text-sm text-white" placeholder="Farm name" value={form.name} onChange={e=>setForm({...form,name:e.target.value})}/>
      <div className="grid grid-cols-2 gap-3">
        <select className="bg-gray-800 border border-gray-700 rounded-lg p-2 text-sm text-white" value={form.state} onChange={e=>setForm({...form,state:e.target.value})}>{['telangana','andhra_pradesh','karnataka','maharashtra','tamil_nadu'].map(s=><option key={s} value={s}>{s.replace(/_/g,' ')}</option>)}</select>
        <input className="bg-gray-800 border border-gray-700 rounded-lg p-2 text-sm text-white" placeholder="District" value={form.district} onChange={e=>setForm({...form,district:e.target.value})}/>
      </div>
      <div className="grid grid-cols-3 gap-3">
        <input type="number" className="bg-gray-800 border border-gray-700 rounded-lg p-2 text-sm text-white" placeholder="Acres" value={form.area_acres} onChange={e=>setForm({...form,area_acres:+e.target.value})}/>
        <select className="bg-gray-800 border border-gray-700 rounded-lg p-2 text-sm text-white" value={form.crops} onChange={e=>setForm({...form,crops:e.target.value})}>{['cotton','paddy','wheat','maize','chilli','soybean'].map(c=><option key={c}>{c}</option>)}</select>
        <select className="bg-gray-800 border border-gray-700 rounded-lg p-2 text-sm text-white" value={form.irrigation} onChange={e=>setForm({...form,irrigation:e.target.value})}>{['rainfed','drip','sprinkler','flood','borewell'].map(i=><option key={i}>{i}</option>)}</select>
      </div>
      <button onClick={create} className="w-full bg-green-600 text-white py-3 rounded-xl font-semibold">Create Farm</button>
    </div>}

    {tab==='twin'&&<div className="space-y-4">
      {twin?<div className="space-y-4">
        <div className="bg-gray-900 border border-green-500/30 rounded-xl p-5"><h3 className="text-green-400 font-semibold mb-3">🌾 Farm Digital Twin</h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
            {[['Health',twin.overall_health||twin.health_score||'Good','text-green-400'],['Risk',twin.risk_level||'Medium','text-yellow-400'],['Soil pH',twin.soil?.ph||twin.soil_ph||'6.5','text-blue-400'],['Next Action',twin.next_action||'Irrigation','text-white']].map(([l,v,c])=><div key={l} className="bg-gray-800 rounded-lg p-3"><div className="text-xs text-gray-500">{l}</div><div className={'text-sm font-bold '+c}>{String(v)}</div></div>)}
          </div>
        </div>
        {pnl&&<div className="bg-gray-900 border border-gray-800 rounded-xl p-5"><h3 className="text-white font-semibold mb-3">💰 P&L</h3>
          <div className="grid grid-cols-3 gap-3">{[['Revenue','₹'+(pnl.total_revenue||pnl.revenue||0).toLocaleString(),'text-green-400'],['Expenses','₹'+(pnl.total_expenses||pnl.expenses||0).toLocaleString(),'text-red-400'],['Profit','₹'+(pnl.net_profit||pnl.profit||0).toLocaleString(),'text-yellow-400']].map(([l,v,c])=><div key={l} className="bg-gray-800 rounded-lg p-3 text-center"><div className={'text-xl font-bold '+c}>{v}</div><div className="text-xs text-gray-500">{l}</div></div>)}</div>
        </div>}
      </div>:<div className="text-gray-500 text-center py-10">Select a farm to view its digital twin</div>}
    </div>}
  </div>);
}

'use client';
import { useAppStore } from '@/stores/appStore';
import { t as tr } from '@/i18n/translations';
import { useState } from 'react';
import Link from 'next/link';
import { api2 } from '@/lib/api';

export default function SafetyCardPage(){
  const { language } = useAppStore();
  const[name,setName]=useState('');const[data,setData]=useState<any>(null);
  const presets=['chlorantraniliprole','neem_oil','endosulfan','monocrotophos','carbofuran'];
  const search=(n:string)=>{setName(n);api2.safetyCard(n).then(r=>r.data&&setData(r.data as any))};
  return(<div className="min-h-screen bg-gray-950 p-6 max-w-4xl mx-auto">
    <div className="flex items-center gap-3 mb-6"><Link href="/" className="text-gray-500 hover:text-white text-lg">←</Link><h1 className="text-xl font-bold text-white">⚠️ {tr('safety_title',language)}</h1></div>
    <div className="flex gap-2 mb-4 flex-wrap">{presets.map(p=><button key={p} onClick={()=>search(p)} className={'px-3 py-1.5 rounded-lg text-xs '+(name===p?'bg-green-600 text-white':'bg-gray-800 text-gray-300 border border-gray-700')}>{p}</button>)}</div>
    <div className="flex gap-2 mb-6"><input className="flex-1 bg-gray-800 border border-gray-700 rounded-lg p-2 text-sm text-white" placeholder="Search pesticide..." value={name} onChange={e=>setName(e.target.value)}/><button onClick={()=>search(name)} className="bg-green-600 text-white px-4 py-2 rounded-lg text-sm">Search</button></div>
    {data&&<div className={`bg-gray-900 border rounded-xl p-6 ${data.status==='BANNED'?'border-red-500':'border-gray-800'}`}>
      {data.status==='BANNED'?<div className="space-y-4">
        <div className="bg-red-500/20 border border-red-500/50 rounded-xl p-4 text-center"><div className="text-3xl mb-2">🚫</div><div className="text-red-400 text-xl font-bold">BANNED PESTICIDE</div><div className="text-red-300 text-sm mt-1">{data.reason}</div></div>
        <div className="bg-green-500/10 border border-green-500/30 rounded-xl p-4"><h3 className="text-green-400 font-semibold mb-2">✅ Safe Alternatives</h3><div className="space-y-1">{data.alternatives?.map((a:string)=><div key={a} className="text-sm text-gray-300">• {a}</div>)}</div></div>
      </div>:<div className="space-y-4">
        <div className="flex justify-between items-center"><h2 className="text-xl font-bold text-white">{data.name}</h2>{data.organic_approved&&<span className="bg-green-600 text-white text-xs px-3 py-1 rounded-full">Organic ✓</span>}</div>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
          {[['Dose',data.dose,'text-green-400'],['PHI',data.phi_days+' days','text-yellow-400'],['Toxicity',data.toxicity,'text-blue-400'],['Brand',data.brand,'text-gray-300']].map(([l,v,c])=><div key={l} className="bg-gray-800 rounded-lg p-3"><div className="text-xs text-gray-500">{l}</div><div className={'text-sm font-semibold '+c}>{v}</div></div>)}
        </div>
        <div className="bg-gray-800 rounded-lg p-3"><div className="text-xs text-gray-500 mb-1">Target Pests</div><div className="text-sm text-white">{data.target}</div></div>
        <div className="bg-yellow-500/10 border border-yellow-500/20 rounded-lg p-3"><div className="text-xs text-yellow-400 mb-1">Safety Gear Required</div><div className="flex gap-2">{data.safety_gear?.map((g:string)=><span key={g} className="bg-yellow-500/20 text-yellow-300 text-xs px-2 py-1 rounded">{g}</span>)}</div></div>
        <div className="bg-red-500/10 border border-red-500/20 rounded-lg p-3"><div className="text-xs text-red-400 mb-1">First Aid</div><div className="text-sm text-gray-300">{data.first_aid}</div></div>
      </div>}
    </div>}
  </div>);
}

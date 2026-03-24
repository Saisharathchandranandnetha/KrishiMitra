'use client';
import { useAppStore } from '@/stores/appStore';
import { t as tr } from '@/i18n/translations';
import { useState, useEffect } from 'react';
import Link from 'next/link';
import { api2 } from '@/lib/api';

export default function EmergencyPage(){
  const { language } = useAppStore();
  const[type,setType]=useState('');const[crop,setCrop]=useState('cotton');const[data,setData]=useState<any>(null);const[loading,setLoading]=useState(false);
  const handle=(t:string)=>{setType(t);setLoading(true);api2.emergency(t,crop).then(r=>{setData(r.data);setLoading(false)})};
  return(<div className="min-h-screen bg-gray-950 p-6 max-w-4xl mx-auto">
    <div className="flex items-center gap-3 mb-6"><Link href="/" className="text-gray-500 hover:text-white text-lg">←</Link><h1 className="text-xl font-bold text-red-400">🚨 Emergency Mode</h1></div>
    <select className="bg-gray-800 border border-gray-700 rounded-lg p-2 text-white text-sm mb-4" value={crop} onChange={e=>setCrop(e.target.value)}>{['cotton','paddy','wheat','maize','chilli'].map(c=><option key={c}>{c}</option>)}</select>
    <div className="grid grid-cols-3 gap-4 mb-6">{[['flood','🌊','Flood'],['drought','☀️','Drought'],['pest_outbreak','🐛','Pest']].map(([t,i,l])=><button key={t} onClick={()=>handle(t)} className={'bg-gray-900 border rounded-xl p-6 text-center hover:border-red-500/50 transition-all '+(type===t?'border-red-500/50':'border-gray-800')}><div className="text-4xl mb-2">{i}</div><div className="text-sm font-semibold text-white">{l}</div></button>)}</div>
    {loading&&<div className="text-gray-500 text-center py-10">Getting emergency protocol...</div>}
    {data&&<div className="space-y-4">
      <div className="bg-gray-900 border border-red-500/30 rounded-xl p-5"><h3 className="font-semibold text-red-400 mb-3">⚡ Immediate Actions</h3>{data.immediate_actions?.map((a:string,i:number)=><div key={i} className="text-sm text-gray-300 py-1">• {a}</div>)}</div>
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-5"><h3 className="font-semibold text-yellow-400 mb-3">🌱 Recovery</h3>{data.crop_recovery?.map((a:string,i:number)=><div key={i} className="text-sm text-gray-300 py-1">• {a}</div>)}</div>
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-5"><h3 className="font-semibold text-blue-400 mb-3">💰 Financial Steps</h3>{data.financial_steps?.map((a:string,i:number)=><div key={i} className="text-sm text-gray-300 py-1">• {a}</div>)}</div>
      {data.helpline_numbers&&<div className="bg-gray-900 border border-green-500/30 rounded-xl p-5"><h3 className="font-semibold text-green-400 mb-3">📞 Helplines</h3>{Object.entries(data.helpline_numbers).map(([k,v]:any)=><div key={k} className="flex justify-between text-sm py-1"><span className="text-gray-300">{k}</span><a href={'tel:'+v} className="text-green-400 font-semibold">{v}</a></div>)}</div>}
    </div>}
  </div>);
}
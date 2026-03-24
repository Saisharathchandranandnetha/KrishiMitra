'use client';
import { useAppStore } from '@/stores/appStore';
import { t as tr } from '@/i18n/translations';
import { useState, useEffect } from 'react';
import Link from 'next/link';
import { api2 } from '@/lib/api';

export default function FertilizerPage(){
  const { language } = useAppStore();
  const[crop,setCrop]=useState('paddy');const[area,setArea]=useState(2);const[soil,setSoil]=useState('medium');const[stage,setStage]=useState('vegetative');const[data,setData]=useState<any>(null);
  useEffect(()=>{api2.fertilizer(crop,area,soil,stage).then(r=>r.data&&setData(r.data as any))},[crop,area,soil,stage]);
  return(<div className="min-h-screen bg-gray-950 p-6 max-w-4xl mx-auto">
    <div className="flex items-center gap-3 mb-6"><Link href="/" className="text-gray-500 hover:text-white text-lg">←</Link><h1 className="text-xl font-bold text-white">🧪 Fertilizer Calculator</h1></div>
    <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-6">
      <select className="bg-gray-800 border border-gray-700 rounded-lg p-2 text-sm text-white" value={crop} onChange={e=>setCrop(e.target.value)}>{['paddy','cotton','wheat','maize','chilli','soybean'].map(c=><option key={c}>{c}</option>)}</select>
      <input type="number" className="bg-gray-800 border border-gray-700 rounded-lg p-2 text-sm text-white" value={area} onChange={e=>setArea(+e.target.value)} min={0.5} step={0.5}/>
      <select className="bg-gray-800 border border-gray-700 rounded-lg p-2 text-sm text-white" value={soil} onChange={e=>setSoil(e.target.value)}>{['light','medium','heavy'].map(s=><option key={s}>{s}</option>)}</select>
      <select className="bg-gray-800 border border-gray-700 rounded-lg p-2 text-sm text-white" value={stage} onChange={e=>setStage(e.target.value)}>{['sowing','vegetative','flowering','fruiting'].map(s=><option key={s}>{s}</option>)}</select>
    </div>
    {data&&<div className="space-y-4">
      <div className="grid grid-cols-3 gap-3">{[{l:'Nitrogen',v:data.nitrogen_kg_per_acre,c:'text-green-400'},{l:'Phosphorus',v:data.phosphorus_kg_per_acre,c:'text-blue-400'},{l:'Potassium',v:data.potassium_kg_per_acre,c:'text-yellow-400'}].map(n=>(<div key={n.l} className="bg-gray-900 border border-gray-800 rounded-xl p-4 text-center"><div className={'text-2xl font-bold '+n.c}>{n.v} kg</div><div className="text-xs text-gray-400">{n.l}</div></div>))}</div>
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-4"><p className="text-sm text-gray-300">{data.application_method}</p></div>
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-4"><h3 className="text-sm font-semibold text-white mb-2">🌿 Organic Alternatives</h3>{data.organic_alternatives?.map((o:string,i:number)=><div key={i} className="text-xs text-gray-400">• {o}</div>)}</div>
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-3 text-center text-lg font-bold text-green-400">₹{data.estimated_cost?.toLocaleString()} estimated</div>
    </div>}
  </div>);
}
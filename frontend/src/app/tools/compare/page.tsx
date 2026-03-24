'use client';
import { useAppStore } from '@/stores/appStore';
import { t as tr } from '@/i18n/translations';
import { useState, useEffect } from 'react';
import Link from 'next/link';
import { api2 } from '@/lib/api';

export default function ComparePage(){
  const { language } = useAppStore();
  const[a,setA]=useState('cotton');const[b,setB]=useState('soybean');const[data,setData]=useState<any>(null);
  const crops=['cotton','paddy','wheat','maize','soybean','chilli','groundnut'];
  useEffect(()=>{api2.compareCrops(a,b).then(r=>r.data&&setData(r.data as any))},[a,b]);
  return(<div className="min-h-screen bg-gray-950 p-6 max-w-4xl mx-auto">
    <div className="flex items-center gap-3 mb-6"><Link href="/" className="text-gray-500 hover:text-white text-lg">←</Link><h1 className="text-xl font-bold text-white">⚖️ Crop Comparison</h1></div>
    <div className="grid grid-cols-2 gap-4 mb-6"><select className="bg-gray-800 border border-gray-700 rounded-lg p-2 text-white" value={a} onChange={e=>setA(e.target.value)}>{crops.map(c=><option key={c}>{c}</option>)}</select><select className="bg-gray-800 border border-gray-700 rounded-lg p-2 text-white" value={b} onChange={e=>setB(e.target.value)}>{crops.map(c=><option key={c}>{c}</option>)}</select></div>
    {data?.comparison&&<div><div className="grid grid-cols-2 gap-4">{[a,b].map(crop=>{const d=data.comparison[crop];return d?(<div key={crop} className={'bg-gray-900 border rounded-xl p-5 '+(data.recommendation?.includes(crop)?'border-green-500/50':'border-gray-800')}>
      {data.recommendation?.includes(crop)&&<span className="text-[10px] bg-green-500/20 text-green-400 px-2 py-0.5 rounded-full">⭐ Better</span>}
      <h3 className="font-semibold text-white text-lg mt-2 capitalize">{crop}</h3>
      <div className="space-y-2 mt-3 text-xs">{[['Yield',d.yield_per_acre+'q/ac'],['Revenue','₹'+d.revenue?.toLocaleString()],['Cost','₹'+d.input_cost?.toLocaleString()],['Profit','₹'+d.profit?.toLocaleString()],['Water',d.water_requirement],['Risk',d.risk_level]].map(([k,v])=><div key={k} className="flex justify-between"><span className="text-gray-500">{k}</span><span className="text-white">{v}</span></div>)}</div>
    </div>):null})}</div>{data.recommendation&&<div className="bg-gray-900 border border-gray-800 rounded-xl p-4 text-center mt-4 text-green-400 font-semibold">{data.recommendation}</div>}</div>}
  </div>);
}
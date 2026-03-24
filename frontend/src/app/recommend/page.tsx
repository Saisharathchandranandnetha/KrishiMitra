'use client';
import { useAppStore } from '@/stores/appStore';
import { t as tr } from '@/i18n/translations';
import { useState, useEffect } from 'react';
import Link from 'next/link';
import { api2 } from '@/lib/api';

export default function RecommendPage(){
  const { language } = useAppStore();
  const[state,setState]=useState('telangana');const[season,setSeason]=useState('kharif');const[data,setData]=useState<any>(null);
  useEffect(()=>{api2.recommendCrop(state,season).then(r=>r.data&&setData(r.data as any))},[state,season]);
  return(<div className="min-h-screen bg-gray-950 p-6 max-w-4xl mx-auto">
    <div className="flex items-center gap-3 mb-6"><Link href="/" className="text-gray-500 hover:text-white text-lg">←</Link><h1 className="text-xl font-bold text-white">🌱 {tr('recommend_title',language)}</h1></div>
    <div className="flex gap-3 mb-6">
      <select className="bg-gray-800 border border-gray-700 rounded-lg p-2 text-sm text-white" value={state} onChange={e=>setState(e.target.value)}><option value="telangana">Telangana</option><option value="andhra_pradesh">Andhra Pradesh</option><option value="maharashtra">Maharashtra</option><option value="karnataka">Karnataka</option></select>
      <div className="flex gap-2">{['kharif','rabi','zaid'].map(s=><button key={s} onClick={()=>setSeason(s)} className={'px-4 py-2 rounded-lg text-sm capitalize '+(season===s?'bg-green-600 text-white':'bg-gray-800 text-gray-300 border border-gray-700')}>{s}</button>)}</div>
    </div>
    {data?.recommendations&&<div className="space-y-4">
      {data.recommendations.map((c:any,i:number)=><div key={i} className="bg-gray-900 border border-gray-800 rounded-xl p-5 hover:border-green-500/30 transition-colors">
        <div className="flex justify-between items-start mb-3"><h3 className="text-lg font-bold text-white">{c.crop}</h3><span className={'text-xs px-3 py-1 rounded-full '+(c.profit_potential==='High'?'bg-green-500/20 text-green-400':'bg-yellow-500/20 text-yellow-400')}>{c.profit_potential} Profit</span></div>
        <p className="text-sm text-gray-300 mb-3">{c.reason}</p>
        <div className="flex gap-4 text-xs"><span className="text-gray-500">Risk: <span className={c.risk==='Low'?'text-green-400':'text-yellow-400'}>{c.risk}</span></span><span className="text-gray-500">Water: <span className="text-blue-400">{c.water_need}</span></span></div>
      </div>)}
    </div>}
  </div>);
}

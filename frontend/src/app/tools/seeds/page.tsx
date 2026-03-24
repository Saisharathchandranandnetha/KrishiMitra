'use client';
import { useAppStore } from '@/stores/appStore';
import { t as tr } from '@/i18n/translations';
import { useState, useEffect } from 'react';
import Link from 'next/link';
import { api2 } from '@/lib/api';

export default function SeedsPage(){
  const { language } = useAppStore();
  const[crop,setCrop]=useState('cotton');const[data,setData]=useState<any>(null);
  useEffect(()=>{api2.seeds(crop).then(r=>r.data&&setData(r.data as any))},[crop]);
  return(<div className="min-h-screen bg-gray-950 p-6 max-w-4xl mx-auto">
    <div className="flex items-center gap-3 mb-6"><Link href="/" className="text-gray-500 hover:text-white text-lg">←</Link><h1 className="text-xl font-bold text-white">🌱 Seed Varieties</h1></div>
    <div className="flex gap-2 mb-6">{['cotton','paddy','wheat','maize'].map(c=><button key={c} onClick={()=>setCrop(c)} className={'px-3 py-1.5 rounded-lg text-xs font-medium '+(crop===c?'bg-green-600 text-white':'bg-gray-800 text-gray-300 border border-gray-700')}>{c}</button>)}</div>
    <div className="grid md:grid-cols-2 gap-4">{data?.varieties?.map((v:any,i:number)=>(<div key={i} className={'bg-gray-900 border rounded-xl p-5 '+(i===0?'border-green-500/50':'border-gray-800')}>
      {i===0&&<span className="text-[10px] bg-green-500/20 text-green-400 px-2 py-0.5 rounded-full">⭐ Recommended</span>}
      <h3 className="font-semibold text-white mt-2">{v.variety||v.name}</h3>
      <div className="grid grid-cols-2 gap-2 mt-3 text-xs"><div className="text-gray-400">Duration: <span className="text-white">{v.duration_days}d</span></div><div className="text-gray-400">Yield: <span className="text-white">{v.yield_potential||v.yield_potential_quintals_per_acre+'q/ac'}</span></div><div className="text-gray-400">Water: <span className="text-white">{v.water_need}</span></div><div className="text-gray-400">Price: <span className="text-white">₹{v.price_per_packet||v.price_per_kg}</span></div></div>
      <div className="text-xs text-green-400 mt-2">{v.best_for}</div>
    </div>))}</div>
  </div>);
}
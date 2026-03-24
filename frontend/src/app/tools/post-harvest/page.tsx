'use client';
import { useAppStore } from '@/stores/appStore';
import { t as tr } from '@/i18n/translations';
import { useState, useEffect } from 'react';
import Link from 'next/link';
import { api2 } from '@/lib/api';

export default function PostHarvestPage(){
  const { language } = useAppStore();
  const[crop,setCrop]=useState('paddy');const[data,setData]=useState<any>(null);
  useEffect(()=>{api2.postHarvest(crop).then(r=>r.data&&setData(r.data as any))},[crop]);
  return(<div className="min-h-screen bg-gray-950 p-6 max-w-4xl mx-auto">
    <div className="flex items-center gap-3 mb-6"><Link href="/" className="text-gray-500 hover:text-white text-lg">←</Link><h1 className="text-xl font-bold text-white">📦 Post-Harvest Guide</h1></div>
    <div className="flex gap-2 mb-6">{['paddy','cotton','chilli'].map(c=><button key={c} onClick={()=>setCrop(c)} className={'px-3 py-1.5 rounded-lg text-xs '+(crop===c?'bg-green-600 text-white':'bg-gray-800 text-gray-300 border border-gray-700')}>{c}</button>)}</div>
    {data&&<div className="space-y-4">
      <div className="grid grid-cols-2 gap-3"><div className="bg-gray-900 border border-gray-800 rounded-xl p-4"><div className="text-sm font-semibold text-white">Storage</div><div className="text-xs text-gray-400">{data.storage_type}</div></div><div className="bg-gray-900 border border-gray-800 rounded-xl p-4"><div className="text-sm font-semibold text-white">Max Duration</div><div className="text-xs text-green-400">{data.max_storage_days} days</div></div></div>
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-4"><h3 className="text-sm font-semibold text-white mb-2">⚠️ Risks</h3>{data.spoilage_risk_factors?.map((r:string,i:number)=><div key={i} className="text-xs text-red-400">• {r}</div>)}</div>
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-4"><h3 className="text-sm font-semibold text-white mb-2">✅ Tips</h3>{data.preservation_tips?.map((t:string,i:number)=><div key={i} className="text-xs text-gray-300">• {t}</div>)}</div>
    </div>}
  </div>);
}
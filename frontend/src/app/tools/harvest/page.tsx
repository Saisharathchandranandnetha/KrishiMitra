'use client';
import { useAppStore } from '@/stores/appStore';
import { t as tr } from '@/i18n/translations';
import { useState, useEffect } from 'react';
import Link from 'next/link';
import { api2 } from '@/lib/api';

export default function HarvestPage(){
  const { language } = useAppStore();
  const[crop,setCrop]=useState('cotton');const[date,setDate]=useState('2025-06-15');const[data,setData]=useState<any>(null);
  useEffect(()=>{api2.harvest(crop,date).then(r=>r.data&&setData(r.data as any))},[crop,date]);
  return(<div className="min-h-screen bg-gray-950 p-6 max-w-4xl mx-auto">
    <div className="flex items-center gap-3 mb-6"><Link href="/" className="text-gray-500 hover:text-white text-lg">←</Link><h1 className="text-xl font-bold text-white">🌾 Harvest Timing</h1></div>
    <div className="grid grid-cols-2 gap-3 mb-6"><select className="bg-gray-800 border border-gray-700 rounded-lg p-2 text-white" value={crop} onChange={e=>setCrop(e.target.value)}>{['cotton','paddy','wheat','maize','chilli'].map(c=><option key={c}>{c}</option>)}</select><input type="date" className="bg-gray-800 border border-gray-700 rounded-lg p-2 text-white" value={date} onChange={e=>setDate(e.target.value)}/></div>
    {data&&<div className="space-y-4"><div className="bg-gray-900 border border-gray-800 rounded-xl p-6 text-center"><div className="text-3xl font-bold text-green-400">{data.optimal_harvest_date}</div><div className="text-sm text-gray-400">{data.days_to_maturity} days | Stage: {data.current_growth_stage}</div></div><div className="bg-gray-900 border border-gray-800 rounded-xl p-4 text-sm text-gray-300">{data.combined_recommendation}</div></div>}
  </div>);
}
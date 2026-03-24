'use client';
import { useAppStore } from '@/stores/appStore';
import { t as tr } from '@/i18n/translations';
import { useState, useEffect } from 'react';
import Link from 'next/link';
import { api2 } from '@/lib/api';

export default function IrrigationPage(){
  const { language } = useAppStore();
  const[crop,setCrop]=useState('cotton');const[soil,setSoil]=useState('loamy');const[m,setM]=useState(0.2);const[data,setData]=useState<any>(null);
  useEffect(()=>{api2.irrigation(crop,soil,m).then(r=>r.data&&setData(r.data as any))},[crop,soil,m]);
  return(<div className="min-h-screen bg-gray-950 p-6 max-w-4xl mx-auto">
    <div className="flex items-center gap-3 mb-6"><Link href="/" className="text-gray-500 hover:text-white text-lg">←</Link><h1 className="text-xl font-bold text-white">💧 Irrigation Scheduler</h1></div>
    <div className="grid grid-cols-3 gap-3 mb-6">
      <select className="bg-gray-800 border border-gray-700 rounded-lg p-2 text-sm text-white" value={crop} onChange={e=>setCrop(e.target.value)}>{['cotton','paddy','wheat','maize','chilli'].map(c=><option key={c}>{c}</option>)}</select>
      <select className="bg-gray-800 border border-gray-700 rounded-lg p-2 text-sm text-white" value={soil} onChange={e=>setSoil(e.target.value)}>{['sandy','loamy','clay','black_cotton'].map(s=><option key={s}>{s}</option>)}</select>
      <input type="number" className="bg-gray-800 border border-gray-700 rounded-lg p-2 text-sm text-white" value={m} onChange={e=>setM(+e.target.value)} min={0} max={1} step={0.05}/></div>
    {data&&<div className="space-y-4">
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-6 text-center"><div className="text-4xl font-bold text-blue-400">{data.next_irrigation_in_days} days</div><div className="text-sm text-gray-400">Next: {data.next_irrigation_date}</div></div>
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-4 text-sm text-gray-300">{data.advice}</div>
    </div>}
  </div>);
}
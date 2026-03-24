'use client';
import { useAppStore } from '@/stores/appStore';
import { t as tr } from '@/i18n/translations';
import { useState, useEffect } from 'react';
import Link from 'next/link';
import { api2 } from '@/lib/api';

export default function YieldPage(){
  const { language } = useAppStore();
  const[crop,setCrop]=useState('cotton');const[area,setArea]=useState(2);const[irr,setIrr]=useState('rainfed');const[data,setData]=useState<any>(null);
  useEffect(()=>{api2.yieldPred(crop,area,irr).then(r=>r.data&&setData(r.data as any))},[crop,area,irr]);
  return(<div className="min-h-screen bg-gray-950 p-6 max-w-4xl mx-auto">
    <div className="flex items-center gap-3 mb-6"><Link href="/" className="text-gray-500 hover:text-white text-lg">←</Link><h1 className="text-xl font-bold text-white">📈 Yield Prediction</h1></div>
    <div className="grid grid-cols-3 gap-3 mb-6">
      <select className="bg-gray-800 border border-gray-700 rounded-lg p-2 text-sm text-white" value={crop} onChange={e=>setCrop(e.target.value)}>{['cotton','paddy','wheat','maize','soybean'].map(c=><option key={c}>{c}</option>)}</select>
      <input type="number" className="bg-gray-800 border border-gray-700 rounded-lg p-2 text-sm text-white" value={area} onChange={e=>setArea(+e.target.value)}/>
      <select className="bg-gray-800 border border-gray-700 rounded-lg p-2 text-sm text-white" value={irr} onChange={e=>setIrr(e.target.value)}><option value="rainfed">Rainfed</option><option value="irrigated">Irrigated</option></select></div>
    {data&&<div className="grid md:grid-cols-2 gap-4">
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-6 text-center"><div className="text-4xl font-bold text-green-400">{data.total_predicted_yield_quintals||data.predicted_yield_quintals_per_acre} q</div><div className="text-sm text-gray-400">Predicted Yield</div></div>
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-6 text-center"><div className="text-4xl font-bold text-yellow-400">₹{(data.estimated_revenue||0).toLocaleString()}</div><div className="text-sm text-gray-400">Estimated Revenue</div></div>
    </div>}
  </div>);
}
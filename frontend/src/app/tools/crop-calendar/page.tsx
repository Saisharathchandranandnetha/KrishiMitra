'use client';
import { useAppStore } from '@/stores/appStore';
import { t as tr } from '@/i18n/translations';
import { useState, useEffect } from 'react';
import Link from 'next/link';
import { api2 } from '@/lib/api';

const CROPS=['cotton','paddy','wheat','maize','chilli','soybean'];
export default function CropCalendarPage(){
  const { language } = useAppStore();
  const[crop,setCrop]=useState('cotton');const[data,setData]=useState<any>(null);
  useEffect(()=>{api2.cropCalendar(crop).then(r=>r.data&&setData(r.data as any))},[crop]);
  return(<div className="min-h-screen bg-gray-950 p-6 max-w-4xl mx-auto">
    <div className="flex items-center gap-3 mb-6"><Link href="/" className="text-gray-500 hover:text-white text-lg">←</Link><h1 className="text-xl font-bold text-white">📅 Crop Calendar</h1></div>
    <div className="flex gap-2 mb-6 flex-wrap">{CROPS.map(c=><button key={c} onClick={()=>setCrop(c)} className={'px-3 py-1.5 rounded-lg text-xs font-medium '+(crop===c?'bg-green-600 text-white':'bg-gray-800 text-gray-300 border border-gray-700')}>{c}</button>)}</div>
    {data?.activities?<div className="space-y-3">{data.activities.map((a:any,i:number)=>(<div key={i} className="bg-gray-900 border border-gray-800 rounded-xl p-4 flex gap-4">
      <div className="w-14 text-center flex-shrink-0"><div className="text-lg font-bold text-green-400">W{a.week}</div></div>
      <div><h4 className="font-semibold text-white text-sm">{a.activity}</h4><p className="text-xs text-gray-400 mt-1">{a.details}</p>
      {a.estimated_cost>0&&<span className="text-xs text-green-400">₹{a.estimated_cost?.toLocaleString()}</span>}</div>
    </div>))}</div>:<div className="text-gray-500 text-center py-10">Loading...</div>}
  </div>);
}
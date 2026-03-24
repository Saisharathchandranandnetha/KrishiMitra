'use client';
import { useAppStore } from '@/stores/appStore';
import { t as tr } from '@/i18n/translations';
import { useState, useEffect } from 'react';
import Link from 'next/link';
import { api2 } from '@/lib/api';

import { api } from '@/lib/api';
export default function MarketPage(){
  const { language } = useAppStore();
  const[c,setC]=useState('cotton');const[data,setData]=useState<any>(null);
  const crops=['cotton','paddy','wheat','maize','chilli','soybean','groundnut'];
  useEffect(()=>{api.getMarketPrices(c).then(r=>r.data&&setData(r.data as any))},[c]);
  return(<div className="min-h-screen bg-gray-950 p-6 max-w-5xl mx-auto">
    <div className="flex items-center gap-3 mb-6"><Link href="/" className="text-gray-500 hover:text-white text-lg">←</Link><h1 className="text-xl font-bold text-white">📊 {tr('market_title',language)}</h1></div>
    <div className="flex gap-2 mb-6 flex-wrap">{crops.map(cr=><button key={cr} onClick={()=>setC(cr)} className={'px-3 py-1.5 rounded-lg text-xs '+(c===cr?'bg-green-600 text-white':'bg-gray-800 text-gray-300 border border-gray-700')}>{cr}</button>)}</div>
    {data&&<div className="space-y-4">
      <div className="grid grid-cols-3 gap-3">{[['Best Price','₹'+(data.best_mandi?.price_per_quintal||data.best_mandi?.price||'N/A')+'/q','text-green-400'],['Trend',data.price_trend_7d||'stable','text-white'],['Action',(data.recommendation||'hold').toUpperCase(),data.recommendation==='sell_now'?'text-green-400':'text-yellow-400']].map(([l,v,c])=><div key={l} className="bg-gray-900 border border-gray-800 rounded-xl p-4"><div className="text-xs text-gray-500">{l}</div><div className={'text-xl font-bold '+c}>{v}</div></div>)}</div>
      <div className="bg-gray-900 border border-gray-800 rounded-xl overflow-hidden"><table className="w-full text-sm"><thead><tr className="text-gray-500 text-xs border-b border-gray-800"><th className="text-left p-3">Mandi</th><th className="text-right p-3">Price</th><th className="text-right p-3">Distance</th></tr></thead><tbody>{(data.nearby_mandis||[]).map((m:any,i:number)=><tr key={i} className="border-b border-gray-800/50"><td className="p-3 text-white">{m.mandi_name}</td><td className="p-3 text-right text-green-400 font-semibold">₹{m.price_per_quintal}/q</td><td className="p-3 text-right text-gray-500 text-xs">{m.distance_km}km</td></tr>)}</tbody></table></div>
    </div>}
  </div>);
}
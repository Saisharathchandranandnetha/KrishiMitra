'use client';
import { useAppStore } from '@/stores/appStore';
import { t as tr } from '@/i18n/translations';
import { useState, useEffect } from 'react';
import Link from 'next/link';
import { api } from '@/lib/api';

export default function MSPPage(){
  const { language } = useAppStore();
  const[data,setData]=useState<any>(null);const[search,setSearch]=useState('');
  useEffect(()=>{api.getAllMSP().then(r=>{if(r.data){const d=r.data as any;setData(d)}});},[]);
  const entries = data ? Object.entries(data).filter(([k])=>k.toLowerCase().includes(search.toLowerCase())) : [];
  return(<div className="min-h-screen bg-gray-950 p-6 max-w-4xl mx-auto">
    <div className="flex items-center gap-3 mb-6"><Link href="/" className="text-gray-500 hover:text-white text-lg">←</Link><h1 className="text-xl font-bold text-white">💰 MSP Rates ({entries.length} crops)</h1></div>
    <input className="w-full bg-gray-800 border border-gray-700 rounded-lg p-2 text-sm text-white mb-4" placeholder="Search crop..." value={search} onChange={e=>setSearch(e.target.value)}/>
    {entries.length>0?<div className="bg-gray-900 border border-gray-800 rounded-xl overflow-hidden"><table className="w-full text-sm"><thead><tr className="text-gray-500 text-xs border-b border-gray-800"><th className="p-3 text-left">Crop</th><th className="p-3 text-right">MSP (₹/quintal)</th></tr></thead>
    <tbody>{entries.map(([k,v]:any)=><tr key={k} className="border-b border-gray-800/50 hover:bg-gray-800/50"><td className="p-3 text-white capitalize">{k.replace(/_/g,' ')}</td><td className="p-3 text-right font-semibold text-green-400">₹{v?.toLocaleString()}</td></tr>)}</tbody></table></div>
    :<div className="text-gray-500 text-center py-20">Loading MSP data...</div>}
  </div>);
}

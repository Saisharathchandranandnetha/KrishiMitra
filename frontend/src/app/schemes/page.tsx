'use client';
import { useAppStore } from '@/stores/appStore';
import { t as tr } from '@/i18n/translations';
import { useState, useEffect } from 'react';
import Link from 'next/link';
import { api } from '@/lib/api';

export default function SchemesPage(){
  const { language } = useAppStore();
  const[schemes,setSchemes]=useState<any[]>([]);const[open,setOpen]=useState<string|null>(null);
  useEffect(()=>{
    api.getAllSchemes().then(r=>{
      if(r.data){
        const d = r.data as any;
        if(Array.isArray(d)) setSchemes(d);
        else if(typeof d === 'object') setSchemes(Object.entries(d).map(([key, val]:any)=>({id:key,...val})));
      }
    })
  },[]);
  return(<div className="min-h-screen bg-gray-950 p-6 max-w-5xl mx-auto">
    <div className="flex items-center gap-3 mb-6"><Link href="/" className="text-gray-500 hover:text-white text-lg">←</Link><h1 className="text-xl font-bold text-white">🏛️ {tr('schemes_title',language)} ({schemes.length})</h1></div>
    {schemes.length===0&&<div className="text-gray-500 text-center py-20">Loading schemes...</div>}
    <div className="space-y-3">{schemes.map((s:any)=><div key={s.id||s.name} className="bg-gray-900 border border-gray-800 rounded-xl p-5 cursor-pointer hover:border-green-500/30 transition-colors" onClick={()=>setOpen(open===s.name?null:s.name)}>
      <div className="flex justify-between items-start"><div className="flex-1"><h3 className="font-semibold text-white">{s.name}</h3><div className="text-sm text-green-400 mt-1">{s.benefit}</div></div><span className="text-[10px] bg-green-500/20 text-green-400 px-2 py-0.5 rounded-full h-fit ml-3">{s.category||'Central'}</span></div>
      {open===s.name&&<div className="mt-4 pt-3 border-t border-gray-800 text-sm text-gray-300 space-y-3">
        {s.eligibility&&<div><span className="font-semibold text-white">Eligibility: </span>{typeof s.eligibility==='string'?s.eligibility:typeof s.eligibility==='object'?Object.entries(s.eligibility).map(([k,v]:any)=><div key={k} className="ml-4 text-xs text-gray-400">• {k}: {String(v)}</div>):JSON.stringify(s.eligibility)}</div>}
        {s.documents_needed&&<div><span className="font-semibold text-white">Documents: </span><div className="flex flex-wrap gap-1 mt-1">{(Array.isArray(s.documents_needed)?s.documents_needed:[]).map((d:string)=><span key={d} className="bg-gray-800 text-gray-300 text-xs px-2 py-0.5 rounded">{d}</span>)}</div></div>}
        {s.premium&&<div><span className="font-semibold text-white">Premium: </span>{typeof s.premium==='object'?Object.entries(s.premium).map(([k,v]:any)=><span key={k} className="mr-3 text-xs text-yellow-400">{k}: {String(v)}</span>):String(s.premium)}</div>}
        {s.how_to_apply&&<div><span className="font-semibold text-white">How to Apply: </span><span className="text-blue-400">{String(s.how_to_apply)}</span></div>}
        {s.website&&<div><span className="font-semibold text-white">Website: </span><a href={s.website} target="_blank" className="text-blue-400 underline">{s.website}</a></div>}
      </div>}
    </div>)}</div>
  </div>);
}

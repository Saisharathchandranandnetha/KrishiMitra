'use client';
import { useAppStore } from '@/stores/appStore';
import { t as tr } from '@/i18n/translations';
import { useState, useEffect } from 'react';
import Link from 'next/link';
import { api2 } from '@/lib/api';

export default function FallbackPage(){
  const { language } = useAppStore();
  const[data,setData]=useState<any>(null);const[modelResult,setModelResult]=useState<any>(null);const[loading,setLoading]=useState(false);const[query,setQuery]=useState('best fertilizer for cotton in Telangana');
  useEffect(()=>{api2.fallbackChain().then(r=>r.data&&setData(r.data as any))},[]);
  const compare=()=>{setLoading(true);api2.compareModels(query).then(r=>{setModelResult(r.data);setLoading(false)})};
  return(<div className="min-h-screen bg-gray-950 p-6 max-w-5xl mx-auto">
    <div className="flex items-center gap-3 mb-6"><Link href="/" className="text-gray-500 hover:text-white text-lg">←</Link><h1 className="text-xl font-bold text-white">🔄 {tr('fallback_title',language)}</h1></div>
    {data&&<div className="space-y-6">
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-5">
        <h3 className="font-semibold text-white mb-4">Failover Chain</h3>
        <div className="flex items-center gap-2 flex-wrap">
          {data.chain?.map((p:any,i:number)=><div key={i} className="flex items-center gap-2">
            <div className={`bg-gray-800 border rounded-xl p-4 text-center min-w-[120px] ${i===0?'border-green-500':'border-gray-700'}`}>
              <div className={`text-sm font-bold ${i===0?'text-green-400':'text-gray-300'}`}>{p.provider}</div>
              <div className="text-xs text-gray-500">{p.model}</div>
              <div className="text-xs mt-1"><span className={i===0?'text-green-400':'text-gray-500'}>{p.status}</span></div>
              <div className="text-xs text-gray-600">{p.avg_latency_ms}ms</div>
            </div>
            {i<data.chain.length-1&&<span className="text-gray-600 text-xl">→</span>}
          </div>)}
        </div>
        <div className="text-xs text-gray-500 mt-3">💡 {data.failover_logic}</div>
      </div>
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-5">
        <h3 className="font-semibold text-white mb-3">A/B Model Comparison</h3>
        <div className="flex gap-2 mb-4"><input className="flex-1 bg-gray-800 border border-gray-700 rounded-lg p-2 text-sm text-white" value={query} onChange={e=>setQuery(e.target.value)} placeholder="Enter query to compare..."/><button onClick={compare} disabled={loading} className="bg-green-600 text-white px-4 py-2 rounded-lg text-sm disabled:opacity-50">{loading?'Comparing...':'Compare'}</button></div>
        {modelResult?.comparisons&&<div className="grid md:grid-cols-2 gap-4">
          {modelResult.comparisons.map((c:any,i:number)=><div key={i} className="bg-gray-800 border border-gray-700 rounded-xl p-4">
            <div className="flex justify-between mb-2"><span className="text-green-400 font-semibold text-sm">{c.provider}</span><span className="text-gray-500 text-xs">{c.latency_ms}ms</span></div>
            <div className="text-xs text-gray-400 mb-1">{c.model}</div>
            {c.error?<div className="text-red-400 text-xs">{c.error}</div>:<div className="text-gray-300 text-sm leading-relaxed max-h-40 overflow-y-auto">{c.response}</div>}
          </div>)}
        </div>}
      </div>
    </div>}
  </div>);
}

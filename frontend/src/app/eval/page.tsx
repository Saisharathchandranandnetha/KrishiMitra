'use client';
import { useAppStore } from '@/stores/appStore';
import { t as tr } from '@/i18n/translations';
import { useState, useEffect } from 'react';
import Link from 'next/link';
import { api2 } from '@/lib/api';

export default function EvalPage(){
  const { language } = useAppStore();
  const[data,setData]=useState<any>(null);const[loading,setLoading]=useState(false);
  const run=()=>{setLoading(true);api2.runEval().then(r=>{setData(r.data);setLoading(false)})};
  return(<div className="min-h-screen bg-gray-950 p-6 max-w-4xl mx-auto">
    <div className="flex items-center gap-3 mb-6"><Link href="/" className="text-gray-500 hover:text-white text-lg">←</Link><h1 className="text-xl font-bold text-white">🧪 {tr('eval_title',language)}</h1></div>
    <button onClick={run} disabled={loading} className="bg-green-600 text-white px-6 py-3 rounded-xl font-semibold mb-6 w-full disabled:opacity-50">{loading?'Running 12 tests...':'▶ Run All 12 Evaluation Scenarios'}</button>
    {data&&<div className="space-y-4">
      <div className="grid grid-cols-3 gap-3"><div className="bg-gray-900 border border-gray-800 rounded-xl p-4 text-center"><div className="text-3xl font-bold text-green-400">{data.passed}/{data.total}</div><div className="text-xs text-gray-500">Passed</div></div><div className="bg-gray-900 border border-gray-800 rounded-xl p-4 text-center"><div className="text-3xl font-bold text-green-400">{data.reliability_score}%</div><div className="text-xs text-gray-500">Reliability</div></div><div className="bg-gray-900 border border-gray-800 rounded-xl p-4 text-center"><div className="text-3xl font-bold text-red-400">{data.failed}</div><div className="text-xs text-gray-500">Failed</div></div></div>
      <div className="space-y-2">{data.results?.map((r:any)=><div key={r.id} className={'bg-gray-900 border rounded-xl p-4 flex items-center gap-3 '+(r.passed?'border-green-500/30':'border-red-500/30')}><span className="text-lg">{r.passed?'✅':'❌'}</span><div><div className="text-sm font-semibold text-white">{r.id}: {r.name}</div><div className="text-xs text-gray-500">{r.category}</div></div></div>)}</div>
    </div>}
  </div>);
}
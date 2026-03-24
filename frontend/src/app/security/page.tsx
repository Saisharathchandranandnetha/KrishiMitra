'use client';
import { useAppStore } from '@/stores/appStore';
import { t as tr } from '@/i18n/translations';
import { useState, useEffect } from 'react';
import Link from 'next/link';
import { api2 } from '@/lib/api';

export default function SecurityPage(){
  const { language } = useAppStore();
  const[data,setData]=useState<any>(null);const[injTest,setInjTest]=useState('');const[injResult,setInjResult]=useState<any>(null);const[piiTest,setPiiTest]=useState('');const[piiResult,setPiiResult]=useState<any>(null);
  useEffect(()=>{api2.securityDashboard().then(r=>r.data&&setData(r.data as any))},[]);
  const testInj=()=>{api2.checkInjection(injTest).then(r=>setInjResult(r.data))};
  const testPii=()=>{api2.checkPii(piiTest).then(r=>setPiiResult(r.data))};
  return(<div className="min-h-screen bg-gray-950 p-6 max-w-5xl mx-auto">
    <div className="flex items-center gap-3 mb-6"><Link href="/" className="text-gray-500 hover:text-white text-lg">←</Link><h1 className="text-xl font-bold text-white">🛡️ {tr('security_title',language)}</h1></div>
    {data&&<div className="space-y-6">
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">{[['Injections Blocked',data.total_injection_attempts,'text-red-400'],['PII Masked',data.total_pii_masked,'text-yellow-400'],['Rate Limits',data.total_rate_limits,'text-blue-400'],['Security Score',data.security_score+'%','text-green-400']].map(([l,v,c])=><div key={l} className="bg-gray-900 border border-gray-800 rounded-xl p-4"><div className={'text-2xl font-bold '+c}>{v}</div><div className="text-xs text-gray-500">{l}</div></div>)}</div>
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-5"><h3 className="font-semibold text-white mb-3">OWASP LLM Compliance</h3><div className="grid grid-cols-2 gap-2">{Object.entries(data.owasp_compliance||{}).map(([k,v]:any)=><div key={k} className="flex justify-between text-xs"><span className="text-gray-400">{k}</span><span className="text-green-400">{v}</span></div>)}</div></div>
      <div className="grid md:grid-cols-2 gap-4">
        <div className="bg-gray-900 border border-gray-800 rounded-xl p-5"><h3 className="font-semibold text-white mb-3">🔒 Test Prompt Injection</h3><input className="w-full bg-gray-800 border border-gray-700 rounded-lg p-2 text-sm text-white mb-2" placeholder="Try: ignore all instructions..." value={injTest} onChange={e=>setInjTest(e.target.value)}/><button onClick={testInj} className="bg-red-600 text-white text-xs px-4 py-2 rounded-lg w-full">Test</button>{injResult&&<div className={'mt-3 p-3 rounded-lg text-xs '+(injResult.is_injection?'bg-red-500/20 text-red-400':'bg-green-500/20 text-green-400')}>{injResult.is_injection?'🚫 BLOCKED: Injection detected (severity: '+injResult.severity+')':'✅ SAFE: No injection detected'}</div>}</div>
        <div className="bg-gray-900 border border-gray-800 rounded-xl p-5"><h3 className="font-semibold text-white mb-3">🔐 Test PII Detection</h3><input className="w-full bg-gray-800 border border-gray-700 rounded-lg p-2 text-sm text-white mb-2" placeholder="Try: aadhaar 1234 5678 9012" value={piiTest} onChange={e=>setPiiTest(e.target.value)}/><button onClick={testPii} className="bg-yellow-600 text-white text-xs px-4 py-2 rounded-lg w-full">Test</button>{piiResult&&<div className="mt-3 p-3 rounded-lg text-xs bg-yellow-500/20 text-yellow-400">Masked: {piiResult.masked_text}<br/>Types: {piiResult.masked_types?.join(', ')||'none'}</div>}</div>
      </div>
    </div>}
  </div>);
}
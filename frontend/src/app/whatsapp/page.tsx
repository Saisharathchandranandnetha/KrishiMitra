'use client';
import { useAppStore } from '@/stores/appStore';
import { t as tr } from '@/i18n/translations';
import { useState } from 'react';
import Link from 'next/link';
import { api } from '@/lib/api';

export default function WhatsAppPage(){
  const[msgs,setMsgs]=useState<{text:string,from:string,time:string}[]>([
    {text:'🌾 Welcome to KrishiMitra on WhatsApp!\n\nSend your crop question in any language.\nSend a photo for disease diagnosis.\nType "schemes" for government schemes.\nType "price cotton" for market rates.',from:'bot',time:'10:00'},
  ]);
  const[input,setInput]=useState('');const[loading,setLoading]=useState(false);
  const send=async()=>{
    if(!input.trim())return;
    const now=new Date().toLocaleTimeString('en-IN',{hour:'2-digit',minute:'2-digit'});
    setMsgs(p=>[...p,{text:input,from:'user',time:now}]);
    const q=input;setInput('');setLoading(true);
    const r=await api.chat({message:q,language:'en'});
    setLoading(false);
    const reply=r.data?.advisory?.summary||r.error||'Sorry, try again.';
    setMsgs(p=>[...p,{text:reply,from:'bot',time:new Date().toLocaleTimeString('en-IN',{hour:'2-digit',minute:'2-digit'})}]);
  };
  return(<div className="min-h-screen bg-gray-950 flex flex-col items-center p-4">
    <div className="w-full max-w-md">
      <div className="flex items-center gap-3 mb-4"><Link href="/" className="text-gray-500 hover:text-white text-lg">←</Link><h1 className="text-lg font-bold text-white">{tr('whatsapp_title',language)}</h1></div>
      <div className="bg-[#0b141a] rounded-2xl overflow-hidden border border-gray-800 shadow-2xl" style={{height:'70vh'}}>
        <div className="bg-[#1f2c34] p-3 flex items-center gap-3"><div className="w-8 h-8 bg-green-600 rounded-full flex items-center justify-center text-white text-xs font-bold">KM</div><div><div className="text-white text-sm font-semibold">KrishiMitra 🌾</div><div className="text-green-400 text-xs">online · 9 agents active</div></div></div>
        <div className="flex-1 overflow-y-auto p-3 space-y-2" style={{height:'calc(70vh - 110px)',backgroundImage:'url("data:image/svg+xml,%3Csvg width=\'60\' height=\'60\' viewBox=\'0 0 60 60\' xmlns=\'http://www.w3.org/2000/svg\'%3E%3Cpath d=\'M30 5 L35 15 L25 15Z\' fill=\'%23ffffff05\'/%3E%3C/svg%3E")'}}>
          {msgs.map((m,i)=><div key={i} className={`flex ${m.from==='user'?'justify-end':'justify-start'}`}><div className={`max-w-[80%] rounded-xl px-3 py-2 text-sm ${m.from==='user'?'bg-[#005c4b] text-white':'bg-[#1f2c34] text-gray-200'}`}><div className="whitespace-pre-wrap">{m.text}</div><div className="text-[10px] text-gray-500 text-right mt-1">{m.time}</div></div></div>)}
          {loading&&<div className="flex justify-start"><div className="bg-[#1f2c34] rounded-xl px-3 py-2 text-sm text-gray-400">typing...</div></div>}
        </div>
        <div className="bg-[#1f2c34] p-2 flex gap-2"><input className="flex-1 bg-[#2a3942] rounded-full px-4 py-2 text-sm text-white border-0 outline-none" placeholder="Type a message..." value={input} onChange={e=>setInput(e.target.value)} onKeyDown={e=>e.key==='Enter'&&send()}/><button onClick={send} className="w-10 h-10 bg-green-600 rounded-full flex items-center justify-center text-white">→</button></div>
      </div>
      <div className="text-center text-xs text-gray-600 mt-3">This is a mock WhatsApp interface. In production, integrates via WhatsApp Business API.</div>
    </div>
  </div>);
}

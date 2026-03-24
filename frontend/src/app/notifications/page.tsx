'use client';
import { useAppStore } from '@/stores/appStore';
import { t as tr } from '@/i18n/translations';
import { useState, useEffect } from 'react';
import Link from 'next/link';
import { api } from '@/lib/api';

export default function NotificationsPage(){
  const { language } = useAppStore();
  const[ns,setNs]=useState<any[]>([]);
  useEffect(()=>{api.getNotifications().then(r=>{const d=r.data;if(Array.isArray(d))setNs(d);else if(d&&typeof d==='object'&&d.notifications)setNs(d.notifications);else setNs([])})},[]);
  return(<div className="min-h-screen bg-gray-950 p-6 max-w-4xl mx-auto">
    <div className="flex items-center gap-3 mb-6"><Link href="/" className="text-gray-500 hover:text-white text-lg">←</Link><h1 className="text-xl font-bold text-white">🔔 {tr('notifications_title',language)||'Notifications'} ({ns.length})</h1></div>
    {ns.length===0?<div className="bg-gray-900 border border-gray-800 rounded-xl p-10 text-center"><div className="text-3xl mb-3">🔕</div><div className="text-gray-400">No notifications yet. Start chatting with KrishiMitra to get alerts!</div></div>
    :<div className="space-y-3">{ns.map((n:any,i:number)=><div key={i} className="bg-gray-900 border border-gray-800 rounded-xl p-4 flex gap-3">
      <div className="text-2xl">{n.type==='alert'?'⚠️':n.type==='market'?'📊':n.type==='weather'?'🌤️':'📋'}</div>
      <div><div className="text-sm text-white">{n.message||n.title||'Notification'}</div><div className="text-xs text-gray-500 mt-1">{n.timestamp||n.time||''}</div></div>
    </div>)}</div>}
  </div>);
}

'use client';
import { useAppStore } from '@/stores/appStore';
import { t as tr } from '@/i18n/translations';
import { useState, useEffect } from 'react';
import Link from 'next/link';
import { api } from '@/lib/api';

export default function WeatherPage(){
  const { language } = useAppStore();
  const[data,setData]=useState<any>(null);const[lat,setLat]=useState(17.385);const[lon,setLon]=useState(78.487);const[crop,setCrop]=useState('cotton');
  const locations=[{name:'Hyderabad',lat:17.385,lon:78.487},{name:'Warangal',lat:17.978,lon:79.599},{name:'Karimnagar',lat:18.436,lon:79.129},{name:'Nizamabad',lat:18.673,lon:78.094}];
  useEffect(()=>{api.getWeather(lat,lon,crop).then(r=>r.data&&setData(r.data as any))},[lat,lon,crop]);
  return(<div className="min-h-screen bg-gray-950 p-6 max-w-5xl mx-auto">
    <div className="flex items-center gap-3 mb-6"><Link href="/" className="text-gray-500 hover:text-white text-lg">←</Link><h1 className="text-xl font-bold text-white">🌤️ {tr('weather_title',language)}</h1></div>
    <div className="flex gap-2 mb-4 flex-wrap">{locations.map(l=><button key={l.name} onClick={()=>{setLat(l.lat);setLon(l.lon)}} className={'px-3 py-1.5 rounded-lg text-xs '+(lat===l.lat?'bg-blue-600 text-white':'bg-gray-800 text-gray-300 border border-gray-700')}>{l.name}</button>)}</div>
    <div className="flex gap-2 mb-6">{['cotton','paddy','wheat','chilli'].map(c=><button key={c} onClick={()=>setCrop(c)} className={'px-3 py-1.5 rounded-lg text-xs '+(crop===c?'bg-green-600 text-white':'bg-gray-800 text-gray-300 border border-gray-700')}>{c}</button>)}</div>
    {data?<div className="space-y-4">
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        {[['Temperature',data.current?.temp_c?data.current.temp_c+'°C':data.temperature||'--','text-yellow-400'],['Humidity',data.current?.humidity?data.current.humidity+'%':data.humidity||'--','text-blue-400'],['Rain Risk',data.rain_probability||data.current?.rain_prob||'--','text-cyan-400'],['Wind',data.current?.wind_speed?data.current.wind_speed+'km/h':data.wind||'--','text-gray-300']].map(([l,v,c])=><div key={l} className="bg-gray-900 border border-gray-800 rounded-xl p-4"><div className={'text-2xl font-bold '+c}>{v}</div><div className="text-xs text-gray-500">{l}</div></div>)}
      </div>
      {data.spray_window&&<div className="bg-green-500/10 border border-green-500/30 rounded-xl p-4"><h3 className="text-green-400 font-semibold text-sm mb-1">🌿 Spray Window</h3><div className="text-sm text-gray-300">{typeof data.spray_window==='string'?data.spray_window:JSON.stringify(data.spray_window)}</div></div>}
      {data.advisory&&<div className="bg-gray-900 border border-gray-800 rounded-xl p-4"><h3 className="text-white font-semibold text-sm mb-1">Advisory</h3><div className="text-sm text-gray-300">{typeof data.advisory==='string'?data.advisory:data.advisory?.summary||JSON.stringify(data.advisory)}</div></div>}
      {(data.forecast||data.daily_forecast)&&<div className="bg-gray-900 border border-gray-800 rounded-xl p-4"><h3 className="text-white font-semibold text-sm mb-3">7-Day Forecast</h3>
        <div className="grid grid-cols-7 gap-2">{(data.forecast||data.daily_forecast||[]).slice(0,7).map((d:any,i:number)=><div key={i} className="text-center"><div className="text-xs text-gray-500">{d.date||d.day||`Day ${i+1}`}</div><div className="text-sm text-yellow-400">{d.temp_max||d.max_temp||'--'}°</div><div className="text-xs text-blue-400">{d.rain_mm||d.rain||0}mm</div></div>)}</div>
      </div>}
    </div>:<div className="text-gray-500 text-center py-20">Loading weather...</div>}
  </div>);
}

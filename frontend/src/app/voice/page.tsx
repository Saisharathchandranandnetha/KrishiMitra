'use client';
import { useState, useRef, useEffect } from 'react';
import Link from 'next/link';
import { api2 } from '@/lib/api';
import { useAppStore } from '@/stores/appStore';
import { t as tr } from '@/i18n/translations';

export default function VoicePage(){
  const { language, setLanguage } = useAppStore();
  const[mode,setMode]=useState<'idle'|'recording'|'processing'|'speaking'>('idle');
  const[transcript,setTranscript]=useState('');
  const[response,setResponse]=useState('');
  const[steps,setSteps]=useState<any[]>([]);
  const[error,setError]=useState('');
  const[history,setHistory]=useState<{farmer:string,agent:string,lang:string}[]>([]);
  const recognitionRef=useRef<any>(null);
  const[liveText,setLiveText]=useState('');
  const audioRef=useRef<HTMLAudioElement|null>(null);

  useEffect(()=>{
    const SR=(window as any).SpeechRecognition||(window as any).webkitSpeechRecognition;
    if(SR){
      const rec=new SR();
      rec.continuous=false;rec.interimResults=true;
      const langMap:Record<string,string>={en:'en-IN',hi:'hi-IN',te:'te-IN',ta:'ta-IN',kn:'kn-IN'};
      rec.lang=langMap[language]||'en-IN';
      rec.onresult=(e:any)=>{
        const txt=Array.from(e.results).map((r:any)=>r[0].transcript).join('');
        setLiveText(txt);
        if(e.results[0]?.isFinal) setTranscript(txt);
      };
      rec.onend=()=>{};
      rec.onerror=()=>{};
      recognitionRef.current=rec;
    }
  },[language]);

  const startRecording=()=>{
    setError('');setTranscript('');setResponse('');setSteps([]);setLiveText('');
    setMode('recording');
    if(recognitionRef.current){
      const langMap:Record<string,string>={en:'en-IN',hi:'hi-IN',te:'te-IN',ta:'ta-IN',kn:'kn-IN'};
      recognitionRef.current.lang=langMap[language]||'en-IN';
      try{recognitionRef.current.start()}catch(e){}
    }
  };

  const stopRecording=async()=>{
    if(recognitionRef.current){try{recognitionRef.current.stop()}catch(e){}}
    const finalText=transcript||liveText;
    if(!finalText.trim()){setMode('idle');setError(tr('no_speech',language)||'No speech detected. Speak clearly and try again.');return}
    setTranscript(finalText);
    setMode('processing');
    setSteps([{step:'STT',text:finalText,status:'done'}]);

    try{
      const chatRes=await fetch((process.env.NEXT_PUBLIC_API_URL||'http://localhost:8000')+'/api/chat',{
        method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({message:finalText,language})
      });
      const chatData=await chatRes.json();
      if(chatData.success&&chatData.data?.advisory){
        const summary=chatData.data.advisory.summary||'Sorry, could not process.';
        setResponse(summary);
        setSteps(s=>[...s,{step:'9 Agents',summary:summary.substring(0,60)+'...',status:'done'}]);
        setHistory(h=>[...h,{farmer:finalText,agent:summary,lang:language}]);

        // TTS - speak response back
        setMode('speaking');
        setSteps(s=>[...s,{step:'TTS',status:'loading'}]);
        const ttsRes=await api2.tts(summary.substring(0,2500),language);
        if(ttsRes.data?.audio_base64){
          const audio=new Audio('data:audio/wav;base64,'+ttsRes.data.audio_base64);
          audioRef.current=audio;
          audio.onended=()=>setMode('idle');
          audio.play().catch(()=>{
            // Fallback browser TTS
            const u=new SpeechSynthesisUtterance(summary);
            const lm:Record<string,string>={en:'en-IN',hi:'hi-IN',te:'te-IN',ta:'ta-IN',kn:'kn-IN'};
            u.lang=lm[language]||'en-IN';
            u.onend=()=>setMode('idle');
            speechSynthesis.speak(u);
          });
          setSteps(s=>s.map(x=>x.step==='TTS'?{...x,status:'done'}:x));
        }else{
          const u=new SpeechSynthesisUtterance(summary);
          const lm:Record<string,string>={en:'en-IN',hi:'hi-IN',te:'te-IN',ta:'ta-IN',kn:'kn-IN'};
          u.lang=lm[language]||'en-IN';
          u.onend=()=>setMode('idle');
          speechSynthesis.speak(u);
          setSteps(s=>s.map(x=>x.step==='TTS'?{...x,status:'browser_fallback',note:ttsRes.data?.error}:x));
        }
      }else{
        setError(chatData.error||'Failed to get response.');setMode('idle');
      }
    }catch(e){setError('Connection error. Is backend running?');setMode('idle')}
  };

  const stopSpeaking=()=>{if(audioRef.current){audioRef.current.pause()}speechSynthesis.cancel();setMode('idle')};

  const LANGS=[['en','English 🇬🇧'],['hi','हिंदी 🇮🇳'],['te','తెలుగు 🇮🇳'],['ta','தமிழ் 🇮🇳'],['kn','ಕನ್ನಡ 🇮🇳']];
  const statusColors:Record<string,string>={idle:'bg-gray-700 hover:bg-gray-600',recording:'bg-red-600 animate-pulse',processing:'bg-yellow-600 animate-pulse',speaking:'bg-green-600 animate-pulse'};

  return(<div className="min-h-screen bg-gray-950 p-6 max-w-2xl mx-auto">
    <div className="flex items-center gap-3 mb-4"><Link href="/" className="text-gray-500 hover:text-white text-lg">←</Link><h1 className="text-xl font-bold text-white">🎙️ {tr('voice_title',language)}</h1></div>

    {/* Language selector */}
    <div className="flex gap-2 mb-6 justify-center flex-wrap">
      {LANGS.map(([code,label])=><button key={code} onClick={()=>setLanguage(code)} className={'px-4 py-2 rounded-xl text-sm font-medium transition-all '+(language===code?'bg-green-600 text-white shadow-lg shadow-green-500/30':'bg-gray-800 text-gray-300 border border-gray-700 hover:border-green-500/50')}>{label}</button>)}
    </div>

    <div className="text-center text-sm text-gray-400 mb-8">{tr('voice_desc',language)}</div>

    {/* Mic button */}
    <div className="flex flex-col items-center mb-8">
      <button onClick={mode==='idle'?startRecording:mode==='recording'?stopRecording:mode==='speaking'?stopSpeaking:undefined} disabled={mode==='processing'}
        className={`w-36 h-36 rounded-full flex items-center justify-center text-6xl text-white shadow-2xl transition-all transform active:scale-95 ${statusColors[mode]} disabled:opacity-50`}>
        {mode==='idle'?'🎤':mode==='recording'?'⏹️':mode==='processing'?'⏳':'🔊'}
      </button>
      <div className="mt-4 text-sm text-gray-400 font-medium">{tr('mic_'+mode,language)}</div>
      <div className="mt-1 text-xs text-gray-600">{language.toUpperCase()} · {mode==='recording'?'Browser STT':mode==='speaking'?'Sarvam TTS':''}</div>
    </div>

    {/* Live transcript */}
    {(liveText||transcript)&&<div className="bg-gray-900 border border-blue-500/30 rounded-xl p-4 mb-4">
      <div className="text-xs text-blue-400 mb-1">🎤 {language==='hi'?'आपने कहा:':language==='te'?'మీరు అన్నారు:':'You said:'}</div>
      <div className="text-white text-lg">{transcript||liveText}</div>
    </div>}

    {/* Response */}
    {response&&<div className="bg-gray-900 border border-green-500/30 rounded-xl p-4 mb-4">
      <div className="text-xs text-green-400 mb-1">🤖 {tr('app_name',language)}:</div>
      <div className="text-gray-200 text-sm leading-relaxed whitespace-pre-wrap">{response}</div>
    </div>}

    {/* Pipeline */}
    {steps.length>0&&<div className="flex items-center justify-center gap-3 mb-4">
      {steps.map((s,i)=><div key={i} className="flex items-center gap-2">
        <div className={`px-3 py-1.5 rounded-lg text-xs font-medium ${s.status==='done'?'bg-green-500/20 text-green-400 border border-green-500/30':s.status==='loading'?'bg-yellow-500/20 text-yellow-400 border border-yellow-500/30 animate-pulse':'bg-gray-800 text-gray-400 border border-gray-700'}`}>{s.step}</div>
        {i<steps.length-1&&<span className="text-gray-600">→</span>}
      </div>)}
    </div>}

    {/* Error */}
    {error&&<div className="bg-red-500/10 border border-red-500/30 rounded-xl p-4 mb-4 text-sm text-red-400 text-center">{error}</div>}

    {/* History */}
    {history.length>0&&<div className="mt-8">
      <div className="text-xs text-gray-500 mb-3 uppercase tracking-wider">{language==='hi'?'बातचीत इतिहास':language==='te'?'సంభాషణ చరిత్ర':'Conversation History'}</div>
      <div className="space-y-3">{[...history].reverse().map((h,i)=><div key={i} className="bg-gray-900 border border-gray-800 rounded-xl p-4">
        <div className="flex items-start gap-2 mb-2"><span className="text-blue-400">🎤</span><span className="text-white text-sm">{h.farmer}</span></div>
        <div className="flex items-start gap-2"><span className="text-green-400">🤖</span><span className="text-gray-300 text-sm">{h.agent.length>200?h.agent.substring(0,200)+'...':h.agent}</span></div>
        <div className="text-xs text-gray-600 mt-2">{h.lang.toUpperCase()}</div>
      </div>)}</div>
    </div>}
  </div>);
}

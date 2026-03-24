import { create } from 'zustand';

export interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  language?: string;
  image?: string;
  advisory?: any;
  traceId?: string;
  timestamp: Date;
  isStreaming?: boolean;
  cards?: any[];
}

interface AppState {
  // Theme
  theme: 'light' | 'dark';
  toggleTheme: () => void;

  // Language
  language: string;
  setLanguage: (lang: string) => void;

  // Chat
  messages: Message[];
  isLoading: boolean;
  addMessage: (msg: Message) => void;
  updateLastMessage: (updates: Partial<Message>) => void;
  setLoading: (loading: boolean) => void;
  clearMessages: () => void;

  // Active trace
  activeTraceId: string | null;
  setActiveTraceId: (id: string | null) => void;

  // Split screen
  showTrace: boolean;
  toggleTrace: () => void;

  // Farm
  activeFarmId: string | null;
  setActiveFarmId: (id: string | null) => void;

  // Session
  sessionId: string;
  userId: string;
}

export const useAppStore = create<AppState>((set) => ({
  theme: 'dark',
  toggleTheme: () => set((s) => {
    const next = s.theme === 'dark' ? 'light' : 'dark';
    if (typeof document !== 'undefined') {
      document.documentElement.classList.toggle('dark', next === 'dark');
    }
    return { theme: next };
  }),

  language: 'en',
  setLanguage: (lang) => set({ language: lang }),

  messages: [],
  isLoading: false,
  addMessage: (msg) => set((s) => ({ messages: [...s.messages, msg] })),
  updateLastMessage: (updates) => set((s) => {
    const msgs = [...s.messages];
    if (msgs.length > 0) {
      msgs[msgs.length - 1] = { ...msgs[msgs.length - 1], ...updates };
    }
    return { messages: msgs };
  }),
  setLoading: (loading) => set({ isLoading: loading }),
  clearMessages: () => set({ messages: [] }),

  activeTraceId: null,
  setActiveTraceId: (id) => set({ activeTraceId: id }),

  showTrace: false,
  toggleTrace: () => set((s) => ({ showTrace: !s.showTrace })),

  activeFarmId: null,
  setActiveFarmId: (id) => set({ activeFarmId: id }),

  sessionId: typeof crypto !== 'undefined' ? crypto.randomUUID() : 'session-1',
  userId: 'demo-user',
}));

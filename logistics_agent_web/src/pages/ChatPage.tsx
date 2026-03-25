import { useState, useRef, useEffect } from 'react';
import ChatMessage from '../components/ChatMessage';
import { sendMessage, extractApiError } from '../services/api';
import type { ChatMessage as ChatMessageType } from '../types';

const EXAMPLES = [
  '查询订单 T620200611-1001 的运输状态',
  '创建从深圳到洛杉矶的新货运单',
  '发5kg包裹到美国要多少钱',
  '有哪些可用的物流渠道',
];

export default function ChatPage() {
  const [messages, setMessages] = useState<ChatMessageType[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [sessionId, setSessionId] = useState<string | undefined>();
  const [error, setError] = useState('');
  const [lastFailedMsg, setLastFailedMsg] = useState('');
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  const handleSend = async (text?: string) => {
    const msg = (text ?? input).trim();
    if (!msg || loading) return;

    setInput('');
    setError('');

    const userMsg: ChatMessageType = {
      id: crypto.randomUUID(),
      role: 'user',
      content: msg,
      timestamp: new Date(),
    };
    setMessages((prev) => [...prev, userMsg]);
    setLoading(true);

    try {
      const res = await sendMessage(msg, sessionId);
      setSessionId(res.session_id);
      const agentMsg: ChatMessageType = {
        id: crypto.randomUUID(),
        role: 'agent',
        content: res.response,
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, agentMsg]);
    } catch (err: unknown) {
      const apiErr = extractApiError(err);
      setError(apiErr.message);
      setLastFailedMsg(msg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <header className="px-6 py-4 border-b border-gray-200 bg-white">
        <h2 className="text-lg font-semibold text-gray-900">AI 智能对话</h2>
        <p className="text-xs text-gray-500">使用自然语言管理您的跨境物流</p>
      </header>

      {/* Messages area */}
      <div className="flex-1 overflow-y-auto p-6 space-y-1">
        {messages.length === 0 && (
          <div className="flex flex-col items-center justify-center h-full text-gray-400 space-y-6">
            <div className="text-6xl">📦</div>
            <p className="text-lg font-medium text-gray-600">你好！我是物流AI助手</p>
            <p className="text-sm">试试下面的示例，或直接输入您的问题</p>
            <div className="grid grid-cols-2 gap-3 w-full max-w-lg">
              {EXAMPLES.map((ex) => (
                <button
                  key={ex}
                  onClick={() => handleSend(ex)}
                  className="text-left text-xs px-4 py-3 bg-white border border-gray-200 rounded-lg hover:border-blue-300 hover:bg-blue-50 transition-colors text-gray-700"
                >
                  {ex}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((msg) => (
          <ChatMessage key={msg.id} message={msg} />
        ))}

        {loading && (
          <div className="flex items-start gap-3 mb-4">
            <div className="w-8 h-8 rounded-full bg-emerald-500 text-white flex items-center justify-center text-sm">
              🤖
            </div>
            <div className="px-4 py-3 bg-white border border-gray-200 rounded-2xl rounded-bl-md shadow-sm">
              <div className="flex gap-1">
                <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
              </div>
            </div>
          </div>
        )}

        {error && (
          <div className="mx-auto max-w-md bg-red-50 text-red-700 text-sm px-4 py-3 rounded-lg border border-red-200 flex items-center justify-between gap-3">
            <span>⚠️ {error}</span>
            {lastFailedMsg && (
              <button
                onClick={() => { setError(''); setLastFailedMsg(''); handleSend(lastFailedMsg); }}
                className="shrink-0 text-red-700 font-medium hover:text-red-900 underline"
              >
                重试
              </button>
            )}
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      {/* Input area */}
      <div className="px-6 py-4 border-t border-gray-200 bg-white">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            handleSend();
          }}
          className="flex gap-3"
        >
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="输入您的物流问题..."
            disabled={loading}
            className="flex-1 px-4 py-3 border border-gray-300 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent disabled:bg-gray-100"
          />
          <button
            type="submit"
            disabled={!input.trim() || loading}
            className="px-6 py-3 bg-blue-600 text-white text-sm font-medium rounded-xl hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors"
          >
            发送
          </button>
        </form>
      </div>
    </div>
  );
}

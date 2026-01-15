import React, { useState } from 'react';
import Navbar from './Navbar';
import { sendMessage } from '../api';

const ChatInterface = () => {
    const [messages, setMessages] = useState([]);
    const [input, setInput] = useState('');
    const [loading, setLoading] = useState(false);

    const handleSend = async (e) => {
        e.preventDefault();
        if (!input.trim()) return;

        const newMessages = [...messages, { role: 'user', content: input }];
        setMessages(newMessages);
        setInput('');
        setLoading(true);

        try {
            // Pass history (excluding just added user message for context if needed, or all)
            // For simplicity/demo just passing last few messages or empty for now
            // Ideally we transform internal msg structure to API expected structure
            const history = messages.map(m => ({ role: m.role, content: m.content }));

            const res = await sendMessage(input, history);
            setMessages([...newMessages, { role: 'assistant', content: res.data.response }]);
        } catch (err) {
            console.error(err);
            setMessages([...newMessages, { role: 'assistant', content: "Error: Could not get response." }]);
        } finally {
            setLoading(false);
        }
    };

    return (
        <>
            <Navbar />
            <div className="flex flex-col h-[calc(100vh-64px)] max-w-4xl mx-auto p-4">
                <div className="flex-1 overflow-y-auto mb-4 bg-white rounded-lg shadow p-4 space-y-4">
                    {messages.length === 0 && <div className="text-center text-gray-500 mt-10">Start a conversation using Groq LLM</div>}
                    {messages.map((msg, index) => (
                        <div key={index} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                            <div className={`max-w-[80%] rounded-lg px-4 py-2 ${msg.role === 'user' ? 'bg-indigo-600 text-white' : 'bg-gray-200 text-gray-900'
                                }`}>
                                {msg.content}
                            </div>
                        </div>
                    ))}
                    {loading && (
                        <div className="flex justify-start">
                            <div className="bg-gray-200 text-gray-900 rounded-lg px-4 py-2">
                                Typing...
                            </div>
                        </div>
                    )}
                </div>

                <form onSubmit={handleSend} className="flex gap-2">
                    <input
                        type="text"
                        value={input}
                        onChange={(e) => setInput(e.target.value)}
                        placeholder="Type your message..."
                        className="flex-1 rounded-md border-0 py-2 px-3.5 text-gray-900 shadow-sm ring-1 ring-inset ring-gray-300 placeholder:text-gray-400 focus:ring-2 focus:ring-inset focus:ring-indigo-600"
                        disabled={loading}
                    />
                    <button
                        type="submit"
                        className="rounded-md bg-indigo-600 px-3.5 py-2.5 text-center text-sm font-semibold text-white shadow-sm hover:bg-indigo-500 disabled:opacity-50"
                        disabled={loading}
                    >
                        Send
                    </button>
                </form>
            </div>
        </>
    );
};

export default ChatInterface;

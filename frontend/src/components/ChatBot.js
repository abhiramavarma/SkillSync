import React, { useState, useRef, useEffect } from "react";

const ChatBox = ({ onNavigate }) => {
  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState("");
  const [loading, setLoading] = useState(false);
  const [serverStatus, setServerStatus] = useState('connected');
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  
  const handleSendMessage = async () => {
    if (inputValue.trim()) {
      const newMessage = {
        id: Date.now(),
        type: "user",
        content: inputValue,
      };

      setMessages((prev) => [...prev, newMessage]);
      setLoading(true);

      const userMessage = inputValue;
      setInputValue("");

      try {
        // Add a small delay to ensure the server is ready
        await new Promise(resolve => setTimeout(resolve, 100));
        
        const response = await fetch("http://localhost:5001/chat", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "Accept": "application/json",
          },
          body: JSON.stringify({ 
            query: userMessage,
            session_id: `session_${Date.now()}` 
          }),
        });

        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();

        const aiResponse = {
          id: Date.now() + 1,
          type: "ai",
          content: data.message || "Here are the best matches I found:",
          recommendations: data.recommendations || [],
          intent: data.intent || null,
          analysis: data.analysis || null,
        };

        setMessages((prev) => [...prev, aiResponse]);
        setServerStatus('connected');
      } catch (error) {
        const errorResponse = {
          id: Date.now() + 1,
          type: "ai",
          content: `❌ Connection Error: ${error.message}. Make sure Flask server is running on port 5001.`,
          error: true,
        };
        setMessages((prev) => [...prev, errorResponse]);
        setServerStatus('error');
      } finally {
        setLoading(false);
      }
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const RecommendationCard = ({ rec }) => {
    if (rec.error) {
      return (
        <div className="mt-4 p-4 bg-red-50 border-l-4 border-red-400 rounded-r-lg">
          <div className="flex items-center">
            <div className="ml-3">
              <h4 className="text-sm font-medium text-red-800">
                ❌ {rec.role} ({rec.required_skill})
              </h4>
              <p className="mt-2 text-sm text-red-700">{rec.error}</p>
              {rec.suggested_roles && (
                <div className="mt-3">
                  <p className="text-sm font-medium text-red-800 mb-2">💡 Suggested alternatives:</p>
                  <div className="flex flex-wrap gap-2">
                    {rec.suggested_roles.map((role, i) => (
                      <span
                        key={i}
                        className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-red-100 text-red-800"
                      >
                        {role}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      );
    }

    return (
      <div className="mt-4 bg-white rounded-lg shadow-md border border-gray-200 overflow-hidden">
        <div className="bg-gradient-to-r from-blue-50 to-indigo-50 px-6 py-4 border-b border-gray-200">
          <h4 className="text-lg font-semibold text-gray-800">
            {rec.role} – {rec.required_skill}
          </h4>
          <p className="text-sm text-gray-600 mt-1">
            <span className="inline-flex items-center">
              <span className="w-2 h-2 bg-green-400 rounded-full mr-2"></span>
              Needed: {rec.required_count} | Found: {rec.found_count}
            </span>
          </p>
        </div>

        <div className="p-6">
          {rec.recommended?.map((person, i) => (
            <div
              key={i}
              className="bg-gray-50 rounded-lg p-4 mb-4 last:mb-0 hover:bg-gray-100 transition-colors duration-200"
            >
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <h5 className="text-lg font-semibold text-gray-900 mb-2">
                    {person.resource.name}
                  </h5>
                  <div className="space-y-2">
                    <p className="text-sm text-gray-600 flex items-center">
                      <span className="w-4 h-4 mr-2">👔</span>
                      <span className="font-medium">Role:</span>
                      <span className="ml-1">{person.resource.role}</span>
                    </p>
                    <p className="text-sm text-gray-600 flex items-center">
                      <span className="w-4 h-4 mr-2">📍</span>
                      <span className="font-medium">Location:</span>
                      <span className="ml-1">{person.resource.location}</span>
                    </p>
                  </div>
                </div>
                <div className="flex flex-col items-end space-y-2">
                  <div className="text-right">
                    <p className="text-lg font-bold text-green-600">
                      ${person.resource.cost_info?.hourly_rate}/hr
                    </p>
                  </div>
                  <div className="bg-blue-100 text-blue-800 px-3 py-1 rounded-full text-sm font-medium">
                    {Math.round(person.fit_score * 100)}% match
                  </div>
                </div>
              </div>

              {person.resource.skills && person.resource.skills.length > 0 && (
                <div className="mt-4">
                  <p className="text-sm font-medium text-gray-700 mb-2 flex items-center">
                    <span className="w-4 h-4 mr-2">🛠️</span>
                    Skills & Expertise:
                  </p>
                  <div className="flex flex-wrap gap-2">
                    {person.resource.skills.map((skill, idx) => (
                      <span
                        key={idx}
                        className={`inline-flex items-center px-3 py-1 rounded-full text-xs font-medium ${
                          skill.level === 'Expert'
                            ? 'bg-green-100 text-green-800'
                            : skill.level === 'Intermediate'
                            ? 'bg-yellow-100 text-yellow-800'
                            : 'bg-blue-100 text-blue-800'
                        }`}
                      >
                        {skill.name}
                        {skill.level && (
                          <span className="ml-1 text-xs opacity-75">
                            ({skill.level})
                          </span>
                        )}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              <div className="mt-4 pt-3 border-t border-gray-200">
                <div className="flex items-center justify-between">
                  <span className="text-xs text-gray-500">
                    Status: {person.resource.availability || 'Available'}
                  </span>
                  <button className="bg-blue-500 hover:bg-blue-600 text-white text-sm px-4 py-2 rounded-lg transition-colors duration-200 font-medium">
                    Select Resource
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    );
  };

  const ServerStatusIndicator = () => {
    if (serverStatus === 'connected') {
      return (
        <div className="flex items-center text-green-300 text-sm">
          <div className="w-2 h-2 bg-green-400 rounded-full mr-2 animate-pulse"></div>
          AI Assistant Connected
        </div>
      );
    } else if (serverStatus === 'error') {
      return (
        <div className="flex items-center text-red-300 text-sm">
          <div className="w-2 h-2 bg-red-400 rounded-full mr-2"></div>
          Connection Error - Check Server
        </div>
      );
    }
    return null;
  };

  return (
    <div className="flex flex-col h-screen bg-gray-100">
      {/* Header */}
      <div className="bg-gradient-to-r from-blue-600 via-purple-600 to-indigo-700 text-white shadow-lg">
        <div className="max-w-4xl mx-auto px-6 py-6">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-3xl font-bold mb-1 flex items-center">
                <span className="mr-3 text-4xl"></span>
                AI Resource Assistant
              </h2>
              <p className="text-blue-100 text-sm">
                Powered by Gemini AI • Find and allocate the perfect resources for your projects
              </p>
            </div>
            <div className="text-right">
              <ServerStatusIndicator />
            </div>
          </div>
        </div>
      </div>

      {/* Messages Container */}
      <div className="flex-1 overflow-hidden">
        <div className="h-full max-w-4xl mx-auto px-6 py-6">
          <div className="h-full bg-white rounded-lg shadow-sm border border-gray-200 flex flex-col">
            <div className="flex-1 overflow-y-auto p-6 space-y-4">
              {messages.length === 0 && (
                <div className="text-center py-12">
                  <div className="bg-gradient-to-r from-blue-50 to-dark-blue-50 rounded-lg p-8 mx-auto max-w-md">
                    <div className="text-6xl mb-4">👋</div>
                    <h3 className="text-xl font-semibold text-gray-800 mb-2">
                      Welcome to your AI Assistant!
                    </h3>
                    <p className="text-gray-600 mb-4">
                      I'm here to help you find and allocate the perfect resources for your projects.
                    </p>
                    <div className="bg-white rounded-lg p-4 border border-blue-200">
                      <p className="text-sm font-medium text-blue-800 mb-2">Try asking:</p>
                      <div className="space-y-1 text-sm text-blue-600">
                        <div>"I need 2 React developers in India"</div>
                        <div>"Show me available Python developers"</div>
                        <div>"Allocate Sarah to my mobile project"</div>
                      </div>
                    </div>
                  </div>
                </div>
              )}

              {messages.map((message) => (
                <div key={message.id} className="flex items-start space-x-3">
                  {message.type === 'user' ? (
                    <>
                      <div className="flex-shrink-0">
                        <div className="w-8 h-8 bg-blue-500 rounded-full flex items-center justify-center text-white text-sm font-medium">
                          U
                        </div>
                      </div>
                      <div className="flex-1">
                        <div className="bg-blue-500 text-white rounded-lg rounded-tl-none px-4 py-3 max-w-xs lg:max-w-md ml-auto shadow-sm">
                          <p className="text-sm">{message.content}</p>
                        </div>
                      </div>
                    </>
                  ) : (
                    <>
                      <div className="flex-shrink-0">
                        <div className="w-8 h-8 bg-gradient-to-r from-purple-500 to-indigo-500 rounded-full flex items-center justify-center text-white text-sm font-medium">
                          AI
                        </div>
                      </div>
                      <div className="flex-1">
                        <div className={`rounded-lg rounded-tl-none px-4 py-3 shadow-sm ${
                          message.error 
                            ? 'bg-red-50 border border-red-200 text-red-800' 
                            : 'bg-gray-50 border border-gray-200 text-gray-800'
                        }`}>
                          <p className="text-sm whitespace-pre-wrap leading-relaxed">
                            {message.content}
                          </p>

                          {message.recommendations && message.recommendations.length > 0 && (
                            <div className="mt-4">
                              {message.recommendations.map((rec, i) => (
                                <RecommendationCard key={i} rec={rec} />
                              ))}
                            </div>
                          )}

                          {message.analysis && (
                            <div className="mt-3 p-3 bg-blue-50 rounded-lg border border-blue-200">
                              <p className="text-xs font-medium text-blue-800 mb-1">🧠 AI Analysis:</p>
                              <div className="text-xs text-blue-700 space-y-1">
                                <div>Intent: <span className="font-medium">{message.analysis.intent}</span></div>
                                {message.analysis.requirements && Object.keys(message.analysis.requirements).length > 0 && (
                                  <div>Requirements: <span className="font-medium">
                                    {JSON.stringify(message.analysis.requirements)}
                                  </span></div>
                                )}
                              </div>
                            </div>
                          )}
                        </div>
                      </div>
                    </>
                  )}
                </div>
              ))}

              {loading && (
                <div className="flex items-start space-x-3">
                  <div className="flex-shrink-0">
                    <div className="w-8 h-8 bg-gradient-to-r from-purple-500 to-indigo-500 rounded-full flex items-center justify-center text-white text-sm font-medium">
                      AI
                    </div>
                  </div>
                  <div className="flex-1">
                    <div className="bg-gray-50 border border-gray-200 rounded-lg rounded-tl-none px-4 py-3 shadow-sm">
                      <div className="flex items-center space-x-2">
                        <div className="flex space-x-1">
                          <div className="w-2 h-2 bg-blue-400 rounded-full animate-bounce"></div>
                          <div className="w-2 h-2 bg-blue-400 rounded-full animate-bounce" style={{animationDelay: '0.1s'}}></div>
                          <div className="w-2 h-2 bg-blue-400 rounded-full animate-bounce" style={{animationDelay: '0.2s'}}></div>
                        </div>
                        <span className="text-sm text-gray-600">🧠 Analyzing with Gemini AI...</span>
                      </div>
                    </div>
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>

            {/* Input Area */}
            <div className="border-t border-gray-200 p-4 bg-gray-50">
              <div className="flex items-end space-x-3">
                <div className="flex-1">
                  <textarea
                    value={inputValue}
                    onChange={(e) => setInputValue(e.target.value)}
                    onKeyPress={handleKeyPress}
                    placeholder="Describe what resources you need... (Press Enter to send, Shift+Enter for new line)"
                    className="w-full px-4 py-3 border border-gray-300 rounded-lg resize-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-colors duration-200 text-sm"
                    rows="2"
                    disabled={loading}
                  />
                </div>
                <button
                  onClick={handleSendMessage}
                  disabled={loading || !inputValue.trim()}
                  className={`px-6 py-3 rounded-lg font-medium transition-all duration-200 flex items-center space-x-2 ${
                    loading || !inputValue.trim()
                      ? 'bg-gray-300 text-gray-500 cursor-not-allowed'
                      : 'bg-gradient-to-r from-blue-500 to-purple-600 hover:from-blue-600 hover:to-purple-700 text-white shadow-md hover:shadow-lg transform hover:scale-105'
                  }`}
                >
                  {loading ? (
                    <>
                      <div className="w-4 h-4 border-2 border-gray-400 border-t-transparent rounded-full animate-spin"></div>
                      <span className="text-sm">Sending...</span>
                    </>
                  ) : (
                    <>
                      <span className="text-sm font-medium">Send</span>
                      <span className="text-lg">🚀</span>
                    </>
                  )}
                </button>
              </div>
              
              {/* Footer info */}
              <div className="flex items-center justify-between mt-3 text-xs text-gray-500">
                <span>💡 Press Enter to send • Shift+Enter for new line</span>
                <span className="flex items-center">
                  <span className="w-1 h-1 bg-green-400 rounded-full mr-1"></span>
                  Powered by Gemini AI
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ChatBox;
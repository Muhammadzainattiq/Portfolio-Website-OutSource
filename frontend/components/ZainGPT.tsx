"use client"

import { useState, useEffect, useRef } from "react"
import { motion, AnimatePresence } from "framer-motion"
import { MessageSquare, X, Send, Bot, User } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Card } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"

interface Message {
  role: "user" | "bot"
  content: string
}

interface ChatResponse {
  response: string
  section: string | null
}

interface ChatHistory {
  history: Message[]
}

// TODO: Replace with your own backend API endpoint
const API_BASE_URL = "https://your-backend-api.com"

export default function PortfolioGPT() {
  const [isOpen, setIsOpen] = useState(false)
  const [messages, setMessages] = useState<Message[]>([])
  const [inputMessage, setInputMessage] = useState("")
  const [isLoading, setIsLoading] = useState(false)
  const [userId] = useState(() => `user-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`)
  const messagesEndRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLInputElement>(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  useEffect(() => {
    if (isOpen) {
      // Always scroll to bottom when chat opens
      setTimeout(() => {
        scrollToBottom()
      }, 100)
      
      if (inputRef.current) {
        inputRef.current.focus()
      }
    }
  }, [isOpen])

  const handleSendMessage = async () => {
    if (!inputMessage.trim() || isLoading) return

    const userMessage: Message = {
      role: "user",
      content: inputMessage.trim()
    }

    setMessages(prev => [...prev, userMessage])
    setInputMessage("")
    setIsLoading(true)

    try {
      const response = await fetch(`${API_BASE_URL}/api/chat`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          user_id: userId,
          message: inputMessage.trim()
        })
      })

      if (!response.ok) {
        throw new Error("Failed to send message")
      }

      const data: ChatResponse = await response.json()
      
      const botMessage: Message = {
        role: "bot",
        content: data.response
      }

      setMessages(prev => [...prev, botMessage])

      // Handle section navigation
      if (data.section) {
        handleSectionNavigation(data.section)
      }

    } catch (error) {
      console.error("Error sending message:", error)
      const errorMessage: Message = {
        role: "bot",
        content: "Sorry, I'm having trouble connecting right now. Please try again later."
      }
      setMessages(prev => [...prev, errorMessage])
    } finally {
      setIsLoading(false)
    }
  }

  const handleSectionNavigation = (section: string) => {
    const sectionMap: { [key: string]: string } = {
      "About": "about",
      "Skills": "skills", 
      "Projects": "projects",
      "Experience": "experience",
      "Education": "education",
      "Certificates": "certificates",
      "Contact": "contact"
    }

    const sectionId = sectionMap[section]
    if (sectionId) {
      const element = document.getElementById(sectionId)
      if (element) {
        element.scrollIntoView({ behavior: "smooth", block: "start" })
      }
    }
  }

  const loadChatHistory = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/chatHistory/${userId}`)
      if (response.ok) {
        const data: ChatHistory = await response.json()
        setMessages(data.history || [])
      }
    } catch (error) {
      console.error("Error loading chat history:", error)
    }
  }

  useEffect(() => {
    if (isOpen && messages.length === 0) {
      loadChatHistory()
    }
  }, [isOpen, userId])

  // Scroll to bottom when chat history is loaded
  useEffect(() => {
    if (messages.length > 0) {
      setTimeout(() => {
        scrollToBottom()
      }, 100)
    }
  }, [messages.length])

  const formatMessage = (content: string) => {
    // Simple markdown formatting for bot messages
    return content
      .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
      .replace(/\*(.*?)\*/g, '<em>$1</em>')
      .replace(/### (.*?)$/gm, '<h3 class="font-bold text-lg mt-4 mb-2">$1</h3>')
      .replace(/## (.*?)$/gm, '<h2 class="font-bold text-xl mt-4 mb-2">$1</h2>')
      .replace(/\n/g, '<br/>')
  }

  return (
    <>
      {/* Floating Chat Button */}
      <motion.div
        className="fixed bottom-6 right-6 z-50 flex items-center space-x-3"
        initial={{ scale: 0 }}
        animate={{ scale: 1 }}
        transition={{ delay: 2, type: "spring", stiffness: 200 }}
      >
        {/* Text Label */}
        <motion.div
          className="hidden sm:block"
          initial={{ opacity: 0, x: 10 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 2.5, duration: 0.5 }}
        >
          <div className="bg-white/90 dark:bg-gray-900/90 backdrop-blur-sm px-3 py-2 rounded-lg shadow-lg border border-white/20">
            <p className="text-sm font-medium text-gray-800 dark:text-gray-200 whitespace-nowrap">
              Ask Portfolio GPT
            </p>
          </div>
        </motion.div>

        {/* Chat Button */}
        <motion.div
          className="relative"
          animate={{ scale: [1, 1.08, 1] }}
          transition={{ duration: 2.8, repeat: Infinity, repeatType: "mirror", ease: "easeInOut" }}
        >
          <motion.span
            aria-hidden="true"
            className="pointer-events-none absolute inset-0 rounded-full bg-emerald-400/60 blur-2xl"
            animate={{ opacity: [0.6, 0.25, 0.6], scale: [1, 1.25, 1] }}
            transition={{ duration: 3.2, repeat: Infinity, repeatType: "mirror", ease: "easeInOut" }}
          />
          <motion.span
            aria-hidden="true"
            className="pointer-events-none absolute -inset-4 rounded-full border border-emerald-400/40"
            animate={{ opacity: [0.9, 0, 0.9], scale: [1, 1.18, 1] }}
            transition={{ duration: 2.4, repeat: Infinity, ease: "easeInOut" }}
          />
          <Button
            onClick={() => setIsOpen(!isOpen)}
            className="group relative w-16 h-16 rounded-full overflow-hidden bg-gradient-to-r from-emerald-400 via-teal-500 to-emerald-600 shadow-[0_0_35px_rgba(16,185,129,0.65)] hover:shadow-[0_0_45px_rgba(16,185,129,0.85)] transition-all duration-300 border border-white/10"
            size="icon"
          >
            <span className="pointer-events-none absolute inset-0 bg-[radial-gradient(circle_at_30%_30%,rgba(255,255,255,0.8),transparent_55%)] opacity-70 mix-blend-screen transition-opacity duration-300 group-hover:opacity-90" />
            <motion.span
              className="pointer-events-none absolute inset-0"
              animate={{ rotate: [0, 360] }}
              transition={{ duration: 8, repeat: Infinity, ease: "linear" }}
            >
              <span className="absolute -left-6 top-1/2 h-24 w-24 -translate-y-1/2 -rotate-45 bg-gradient-to-r from-transparent via-white/50 to-transparent opacity-0 group-hover:opacity-60 transition-opacity duration-300" />
            </motion.span>
            <span className="relative flex items-center justify-center h-full w-full">
              <AnimatePresence mode="wait">
                {isOpen ? (
                  <motion.div
                    key="close"
                    initial={{ rotate: -90, opacity: 0 }}
                    animate={{ rotate: 0, opacity: 1 }}
                    exit={{ rotate: 90, opacity: 0 }}
                    transition={{ duration: 0.2 }}
                  >
                    <X className="h-6 w-6 text-white" />
                  </motion.div>
                ) : (
                  <motion.div
                    key="chat"
                    initial={{ rotate: 90, opacity: 0 }}
                    animate={{ rotate: 0, opacity: 1 }}
                    exit={{ rotate: -90, opacity: 0 }}
                    transition={{ duration: 0.2 }}
                  >
                    <motion.span
                      className="relative flex items-center justify-center"
                      animate={{ y: [0, -2, 0] }}
                      transition={{ duration: 1.8, repeat: Infinity, ease: "easeInOut" }}
                    >
                      <motion.span
                        className="absolute inset-0 rounded-full border border-white/20"
                        animate={{ rotate: [0, 12, 0], opacity: [0.2, 0.5, 0.2] }}
                        transition={{ duration: 2.4, repeat: Infinity, ease: "easeInOut" }}
                      />
                      <MessageSquare className="relative h-8 w-8 text-white drop-shadow-lg transition-transform duration-300 group-hover:scale-110 group-hover:-rotate-3" />
                      <motion.span
                        aria-hidden="true"
                        className="absolute -bottom-1 -right-1 flex h-4 w-4 items-center justify-center"
                        animate={{ scale: [1, 1.3, 1], opacity: [0.65, 1, 0.65] }}
                        transition={{ duration: 1.8, repeat: Infinity, ease: "easeInOut", delay: 0.3 }}
                      >
                        <span className="absolute h-full w-full rounded-full bg-emerald-200/80 blur-sm" />
                        <span className="relative h-2 w-2 rounded-full bg-white shadow-[0_0_6px_rgba(255,255,255,0.8)] group-hover:shadow-[0_0_10px_rgba(255,255,255,1)]" />
                      </motion.span>
                    </motion.span>
                  </motion.div>
                )}
              </AnimatePresence>
            </span>
          </Button>
        </motion.div>
      </motion.div>

      {/* Chat Dialog */}
      <AnimatePresence>
        {isOpen && (
          <motion.div
            className="fixed bottom-24 right-6 z-40 w-[460px] h-[600px]"
            initial={{ opacity: 0, scale: 0.8, y: 20 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.8, y: 20 }}
            transition={{ type: "spring", stiffness: 300, damping: 30 }}
          >
            <Card className="h-full flex flex-col backdrop-blur-md bg-white/95 dark:bg-gray-900/95 border border-white/20 shadow-2xl">
              {/* Header */}
              <div className="flex items-center justify-between p-4 border-b border-gray-200/20">
                <div className="flex items-center space-x-3">
                  <div className="w-8 h-8 bg-gradient-to-r from-green-500 to-emerald-500 rounded-full flex items-center justify-center">
                    <Bot className="h-4 w-4 text-white" />
                  </div>
                  <div>
                    <h3 className="font-semibold text-gray-800 dark:text-gray-200">Portfolio GPT</h3>
                    <p className="text-xs text-gray-500 dark:text-gray-400">AI Assistant</p>
                  </div>
                </div>
                <Badge variant="outline" className="bg-green-100 text-green-600 border-green-200">
                  Online
                </Badge>
              </div>

              {/* Messages */}
              <div className="flex-1 overflow-y-auto p-4 space-y-4">
                {messages.length === 0 && (
                  <div className="text-center text-gray-500 dark:text-gray-400 py-8">
                    <Bot className="h-12 w-12 mx-auto mb-3 text-gray-300" />
                    <p className="text-sm">Hi! I'm Portfolio GPT, your AI assistant.</p>
                    <p className="text-xs mt-1">Ask me anything about this portfolio!</p>
                  </div>
                )}
                
                {messages.map((message, index) => (
                  <motion.div
                    key={index}
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: index * 0.1 }}
                    className={`flex ${message.role === "user" ? "justify-end" : "justify-start"}`}
                  >
                    <div className={`flex items-start space-x-2 max-w-[80%] ${message.role === "user" ? "flex-row-reverse space-x-reverse" : ""}`}>
                      <div className={`w-6 h-6 rounded-full flex items-center justify-center flex-shrink-0 ${
                        message.role === "user" 
                          ? "bg-blue-500" 
                          : "bg-gradient-to-r from-green-500 to-emerald-500"
                      }`}>
                        {message.role === "user" ? (
                          <User className="h-3 w-3 text-white" />
                        ) : (
                          <Bot className="h-3 w-3 text-white" />
                        )}
                      </div>
                      <div className={`px-3 py-2 rounded-lg text-sm ${
                        message.role === "user"
                          ? "bg-blue-500 text-white"
                          : "bg-gray-100 dark:bg-gray-800 text-gray-800 dark:text-gray-200"
                      }`}>
                        {message.role === "bot" ? (
                          <div 
                            dangerouslySetInnerHTML={{ 
                              __html: formatMessage(message.content) 
                            }}
                          />
                        ) : (
                          message.content
                        )}
                      </div>
                    </div>
                  </motion.div>
                ))}
                
                {isLoading && (
                  <motion.div
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    className="flex justify-start"
                  >
                    <div className="flex items-start space-x-2">
                      <div className="w-6 h-6 rounded-full bg-gradient-to-r from-green-500 to-emerald-500 flex items-center justify-center">
                        <Bot className="h-3 w-3 text-white" />
                      </div>
                      <div className="bg-gray-100 dark:bg-gray-800 px-3 py-2 rounded-lg">
                        <div className="flex space-x-1">
                          <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                          <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: "0.1s" }}></div>
                          <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: "0.2s" }}></div>
                        </div>
                      </div>
                    </div>
                  </motion.div>
                )}
                
                <div ref={messagesEndRef} />
              </div>

              {/* Input */}
              <div className="p-4 border-t border-gray-200/20">
                <div className="flex space-x-2">
                  <Input
                    ref={inputRef}
                    value={inputMessage}
                    onChange={(e) => setInputMessage(e.target.value)}
                    onKeyPress={(e) => e.key === "Enter" && handleSendMessage()}
                    placeholder="Ask me anything..."
                    className="flex-1"
                    disabled={isLoading}
                  />
                  <Button
                    onClick={handleSendMessage}
                    disabled={!inputMessage.trim() || isLoading}
                    size="icon"
                    className="bg-gradient-to-r from-green-500 to-emerald-500 hover:from-green-600 hover:to-emerald-600"
                  >
                    <Send className="h-4 w-4" />
                  </Button>
                </div>
              </div>
            </Card>
          </motion.div>
        )}
      </AnimatePresence>
    </>
  )
}

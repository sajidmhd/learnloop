import React, { useState, useEffect } from 'react';
import { 
  BookOpen, 
  CheckCircle, 
  Clock, 
  Flame, 
  Plus, 
  LogOut, 
  Sparkles, 
  Trash2, 
  FileText, 
  BookMarked, 
  BarChart2, 
  Folder, 
  Youtube, 
  RotateCw, 
  Calendar, 
  ChevronRight, 
  Printer,
  Compass,
  KeyRound,
  Mail,
  User,
  AlertTriangle
} from 'lucide-react';

const API_BASE = "http://localhost:8000/api";

function App() {
  const [token, setToken] = useState(localStorage.getItem("learnloop_token") || "");
  const [user, setUser] = useState(null);
  const [activeTab, setActiveTab] = useState("dashboard");
  const [stats, setStats] = useState(null);
  const [habits, setHabits] = useState([]);
  const [sessions, setSessions] = useState([]);
  const [dueCards, setDueCards] = useState([]);
  const [allCards, setAllCards] = useState([]);
  const [bookmarks, setBookmarks] = useState([]);
  const [aiSuggestion, setAiSuggestion] = useState(null);
  const [loading, setLoading] = useState(false);
  const [notification, setNotification] = useState("");
  
  // Modals / forms state
  const [isHabitModalOpen, setIsHabitModalOpen] = useState(false);
  const [newHabit, setNewHabit] = useState({ topic: "", frequency: "daily", estimated_minutes: 20, category: "programming", start_date: new Date().toISOString().split('T')[0] });
  
  const [newSession, setNewSession] = useState({ topic: "", duration_minutes: 20, notes: "", rating: 4, habit_id: "", bookmark_id: "" });
  const [isSessionLoggerOpen, setIsSessionLoggerOpen] = useState(false);

  const [newBookmark, setNewBookmark] = useState({ title: "", url: "", type: "youtube" });
  const [isBookmarkModalOpen, setIsBookmarkModalOpen] = useState(false);

  const [aiGenerating, setAiGenerating] = useState(false);
  
  // Auth state
  const [authView, setAuthView] = useState("login"); // login, register
  const [authForm, setAuthForm] = useState({ email: "", password: "" });
  const [authError, setAuthError] = useState("");

  // Flashcards Review state
  const [reviewIndex, setReviewIndex] = useState(0);
  const [isCardFlipped, setIsCardFlipped] = useState(false);

  useEffect(() => {
    if (token) {
      localStorage.setItem("learnloop_token", token);
      fetchUserData();
    } else {
      localStorage.removeItem("learnloop_token");
      setUser(null);
    }
  }, [token]);

  useEffect(() => {
    if (user) {
      fetchAllData();
    }
  }, [user]);

  const showNotification = (msg) => {
    setNotification(msg);
    setTimeout(() => setNotification(""), 5000);
  };

  const fetchUserData = async () => {
    try {
      const res = await fetch(`${API_BASE}/auth/me`, {
        headers: { "Authorization": `Bearer ${token}` }
      });
      if (res.status === 401) {
        handleLogout();
        return;
      }
      if (res.ok) {
        const data = await res.json();
        setUser(data);
      }
    } catch (e) {
      console.error("Failed to fetch user data", e);
    }
  };

  const fetchAllData = async () => {
    setLoading(true);
    try {
      const headers = { "Authorization": `Bearer ${token}` };
      
      // Habits
      const resHabits = await fetch(`${API_BASE}/habits`, { headers });
      if (resHabits.ok) setHabits(await resHabits.json());

      // Sessions
      const resSessions = await fetch(`${API_BASE}/sessions`, { headers });
      if (resSessions.ok) setSessions(await resSessions.json());

      // Bookmarks
      const resBookmarks = await fetch(`${API_BASE}/bookmarks`, { headers });
      if (resBookmarks.ok) setBookmarks(await resBookmarks.json());

      // Cards
      const resAllCards = await fetch(`${API_BASE}/flashcards`, { headers });
      if (resAllCards.ok) setAllCards(await resAllCards.json());

      const resDueCards = await fetch(`${API_BASE}/flashcards/due`, { headers });
      if (resDueCards.ok) setDueCards(await resDueCards.json());

      // Suggestions
      const resSuggest = await fetch(`${API_BASE}/ai/suggest`, { headers });
      if (resSuggest.ok) setAiSuggestion(await resSuggest.json());

      // Dashboard stats
      const resStats = await fetch(`${API_BASE}/analytics/dashboard`, { headers });
      if (resStats.ok) setStats(await resStats.json());

    } catch (e) {
      console.error("Error fetching data", e);
    } finally {
      setLoading(false);
    }
  };

  const handleAuth = async (e) => {
    e.preventDefault();
    setAuthError("");
    const path = authView === "login" ? "/auth/login-json" : "/auth/register";
    try {
      const res = await fetch(`${API_BASE}${path}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(authForm)
      });
      const data = await res.json();
      if (!res.ok) {
        setAuthError(data.detail || "Authentication failed");
        return;
      }
      if (authView === "login") {
        setToken(data.access_token);
        showNotification("Welcome back to LearnLoop!");
      } else {
        showNotification("Registered successfully! Please log in.");
        setAuthView("login");
      }
    } catch (err) {
      setAuthError("Network error. Is the server running?");
    }
  };

  const handleLogout = () => {
    setToken("");
    setUser(null);
    localStorage.removeItem("learnloop_token");
  };

  const handleCreateHabit = async (e) => {
    e.preventDefault();
    try {
      const res = await fetch(`${API_BASE}/habits`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Authorization": `Bearer ${token}`
        },
        body: JSON.stringify(newHabit)
      });
      if (res.ok) {
        showNotification(`New habit created for ${newHabit.topic}!`);
        setIsHabitModalOpen(false);
        setNewHabit({ topic: "", frequency: "daily", estimated_minutes: 20, category: "programming", start_date: new Date().toISOString().split('T')[0] });
        fetchAllData();
      }
    } catch (e) {
      console.error("Failed to create habit", e);
    }
  };

  const handleDeleteHabit = async (id) => {
    if (!confirm("Are you sure you want to delete this habit?")) return;
    try {
      const res = await fetch(`${API_BASE}/habits/${id}`, {
        method: "DELETE",
        headers: { "Authorization": `Bearer ${token}` }
      });
      if (res.ok) {
        showNotification("Habit deleted");
        fetchAllData();
      }
    } catch (e) {
      console.error(e);
    }
  };

  const handleCreateSession = async (e) => {
    e.preventDefault();
    setAiGenerating(true);
    try {
      // 1. Log the study session
      const res = await fetch(`${API_BASE}/sessions`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Authorization": `Bearer ${token}`
        },
        body: JSON.stringify({
          topic: newSession.topic,
          duration_minutes: parseInt(newSession.duration_minutes),
          notes: newSession.notes,
          rating: parseInt(newSession.rating),
          habit_id: newSession.habit_id ? parseInt(newSession.habit_id) : null,
          bookmark_id: newSession.bookmark_id ? parseInt(newSession.bookmark_id) : null
        })
      });

      if (res.ok) {
        const loggedSession = await res.json();
        showNotification(`Logged ${newSession.duration_minutes}m session on ${newSession.topic}!`);
        
        // 2. Trigger AI to summarize notes into flashcards
        if (newSession.notes.trim()) {
          const resAi = await fetch(`${API_BASE}/sessions/ai-flashcards`, {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
              "Authorization": `Bearer ${token}`
            },
            body: JSON.stringify({
              topic: newSession.topic,
              notes: newSession.notes
            })
          });
          if (resAi.ok) {
            const cards = await resAi.json();
            if (cards.length > 0) {
              showNotification(`AI generated ${cards.length} spaced-repetition flashcard(s) from your notes!`);
            }
          }
        }

        setIsSessionLoggerOpen(false);
        setNewSession({ topic: "", duration_minutes: 20, notes: "", rating: 4, habit_id: "", bookmark_id: "" });
        fetchAllData();
      }
    } catch (e) {
      console.error(e);
    } finally {
      setAiGenerating(false);
    }
  };

  const handleCreateBookmark = async (e) => {
    e.preventDefault();
    try {
      const res = await fetch(`${API_BASE}/bookmarks`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Authorization": `Bearer ${token}`
        },
        body: JSON.stringify(newBookmark)
      });
      if (res.ok) {
        showNotification("Bookmark saved");
        setIsBookmarkModalOpen(false);
        setNewBookmark({ title: "", url: "", type: "youtube" });
        fetchAllData();
      }
    } catch (e) {
      console.error(e);
    }
  };

  const handleDeleteBookmark = async (id) => {
    try {
      const res = await fetch(`${API_BASE}/bookmarks/${id}`, {
        method: "DELETE",
        headers: { "Authorization": `Bearer ${token}` }
      });
      if (res.ok) {
        showNotification("Bookmark removed");
        fetchAllData();
      }
    } catch (e) {
      console.error(e);
    }
  };

  const handleReviewCard = async (rating) => {
    if (dueCards.length === 0) return;
    const currentCard = dueCards[reviewIndex];
    try {
      const res = await fetch(`${API_BASE}/flashcards/${currentCard.id}/review`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Authorization": `Bearer ${token}`
        },
        body: JSON.stringify({ rating })
      });
      if (res.ok) {
        showNotification(`Submitted review rating ${rating} using SM-2 spacing!`);
        setIsCardFlipped(false);
        
        // Remove from due list or advance index
        setTimeout(() => {
          const nextIndex = reviewIndex;
          // Refresh list from server after updating
          fetchAllData();
          if (reviewIndex >= dueCards.length - 1) {
            setReviewIndex(0);
          }
        }, 300);
      }
    } catch (e) {
      console.error(e);
    }
  };

  const handleDeleteCard = async (id) => {
    if (!confirm("Delete this flashcard?")) return;
    try {
      const res = await fetch(`${API_BASE}/flashcards/${id}`, {
        method: "DELETE",
        headers: { "Authorization": `Bearer ${token}` }
      });
      if (res.ok) {
        showNotification("Flashcard deleted");
        fetchAllData();
      }
    } catch (e) {
      console.error(e);
    }
  };

  const triggerExport = () => {
    window.print();
  };

  if (!token) {
    return (
      <div className="auth-wrapper">
        <div className="glass-card auth-card glow-indigo">
          <div className="auth-header">
            <div className="auth-logo">
              <BookOpen size={40} />
              <span>LearnLoop</span>
            </div>
            <p className="auth-subtitle">Micro-learning & Spaced Repetition Habits Tracker</p>
          </div>
          
          <form onSubmit={handleAuth}>
            {authError && (
              <div style={{ color: '#f87171', background: 'rgba(239, 68, 68, 0.1)', padding: '0.75rem', borderRadius: '6px', marginBottom: '1.25rem', fontSize: '0.85rem', border: '1px solid rgba(239, 68, 68, 0.2)' }}>
                {authError}
              </div>
            )}
            
            <div className="form-group">
              <label>Email Address</label>
              <div style={{ position: 'relative' }}>
                <input 
                  type="email" 
                  className="form-input" 
                  placeholder="name@domain.com"
                  style={{ width: '100%', paddingLeft: '2.5rem' }}
                  value={authForm.email}
                  onChange={(e) => setAuthForm({ ...authForm, email: e.target.value })}
                  required 
                />
                <Mail size={16} style={{ position: 'absolute', left: '1rem', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
              </div>
            </div>

            <div className="form-group">
              <label>Password</label>
              <div style={{ position: 'relative' }}>
                <input 
                  type="password" 
                  className="form-input" 
                  placeholder="••••••••"
                  style={{ width: '100%', paddingLeft: '2.5rem' }}
                  value={authForm.password}
                  onChange={(e) => setAuthForm({ ...authForm, password: e.target.value })}
                  required 
                />
                <KeyRound size={16} style={{ position: 'absolute', left: '1rem', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
              </div>
            </div>

            <button type="submit" className="btn btn-primary" style={{ width: '100%', marginTop: '1rem' }}>
              {authView === "login" ? "Sign In" : "Create Account"}
            </button>
          </form>

          <p style={{ textAlign: 'center', fontSize: '0.85rem', color: 'var(--text-secondary)', marginTop: '1.5rem' }}>
            {authView === "login" ? "Don't have an account? " : "Already have an account? "}
            <span 
              className="auth-toggle-link"
              onClick={() => {
                setAuthView(authView === "login" ? "register" : "login");
                setAuthError("");
              }}
            >
              {authView === "login" ? "Sign Up" : "Log In"}
            </span>
          </p>
        </div>
      </div>
    );
  }

  // Print Header Elements
  const PrintHeader = () => (
    <div className="print-report-header">
      <h1>LearnLoop Learning Report</h1>
      <p>Exported on {new Date().toLocaleDateString()} for {user?.email}</p>
      <div style={{ display: 'flex', justifyContent: 'space-around', margin: '2rem 0', borderBottom: '1px solid #000', paddingBottom: '1rem' }}>
        <div><strong>Total Study Time:</strong> {stats?.total_hours || 0} Hours</div>
        <div><strong>Total Sessions:</strong> {stats?.total_sessions || 0} Logs</div>
        <div><strong>Spaced Repetition Retention:</strong> {stats?.retention_score || 0}%</div>
        <div><strong>Current Streak:</strong> {stats?.streaks?.current_streak || 0} Days</div>
      </div>
    </div>
  );

  return (
    <div className="app-container">
      <PrintHeader />
      
      {/* Top Navbar */}
      <header className="navbar">
        <div className="nav-brand" onClick={() => setActiveTab("dashboard")}>
          <BookOpen size={28} />
          <span>LearnLoop</span>
        </div>
        
        <div className="nav-actions">
          {stats && (
            <div className="nav-stats">
              <div className="stat-item" title="Current streak">
                <Flame size={18} fill="currentColor" />
                <span>{stats.streaks.current_streak}</span>
              </div>
              <div className="stat-item" title="Total hours learned">
                <Clock size={16} />
                <span>{stats.total_hours}h</span>
              </div>
            </div>
          )}
          
          <button onClick={() => setIsSessionLoggerOpen(true)} className="btn btn-primary btn-sm">
            <Plus size={16} />
            <span>Log Study</span>
          </button>

          <button onClick={triggerExport} className="btn btn-secondary btn-icon" title="Export PDF">
            <Printer size={18} />
          </button>
          
          <button onClick={handleLogout} className="btn btn-secondary btn-icon" title="Sign Out">
            <LogOut size={18} />
          </button>
        </div>
      </header>

      {/* Main content body */}
      <main className="main-content">
        {notification && (
          <div className="notification-banner">
            <CheckCircle size={18} />
            <span>{notification}</span>
          </div>
        )}

        {/* Views Navigation Tabs */}
        <div className="tabs-header">
          <button onClick={() => setActiveTab("dashboard")} className={`tab-btn ${activeTab === 'dashboard' ? 'active' : ''}`}>
            <Compass size={18} /> Dashboard
          </button>
          <button onClick={() => setActiveTab("habits")} className={`tab-btn ${activeTab === 'habits' ? 'active' : ''}`}>
            <Folder size={18} /> Habits ({habits.length})
          </button>
          <button onClick={() => setActiveTab("flashcards")} className={`tab-btn ${activeTab === 'flashcards' ? 'active' : ''}`}>
            <Sparkles size={18} /> Spaced Review {dueCards.length > 0 && <span style={{ background: 'var(--accent-warm)', color: '#000', fontSize: '0.7rem', padding: '0.1rem 0.35rem', borderRadius: '10px', fontWeight: 'bold' }}>{dueCards.length}</span>}
          </button>
          <button onClick={() => setActiveTab("bookmarks")} className={`tab-btn ${activeTab === 'bookmarks' ? 'active' : ''}`}>
            <BookMarked size={18} /> Bookmarks ({bookmarks.filter(b => !b.is_completed).length})
          </button>
          <button onClick={() => setActiveTab("analytics")} className={`tab-btn ${activeTab === 'analytics' ? 'active' : ''}`}>
            <BarChart2 size={18} /> Analytics
          </button>
        </div>

        {loading && <div style={{ textAlign: 'center', padding: '3rem', color: 'var(--text-secondary)' }}>Loading LearnLoop components...</div>}

        {/* TAB 1: DASHBOARD */}
        {!loading && activeTab === "dashboard" && (
          <div className="dashboard-grid">
            <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
              {/* Stats overview cards */}
              {stats && (
                <div className="stats-row">
                  <div className="glass-card stat-card">
                    <div className="stat-card-icon"><Clock size={24} /></div>
                    <div className="stat-card-info">
                      <h3>{stats.total_hours}</h3>
                      <p>Total Hours</p>
                    </div>
                  </div>
                  <div className="glass-card stat-card">
                    <div className="stat-card-icon"><Flame size={24} fill="currentColor" /></div>
                    <div className="stat-card-info">
                      <h3>{stats.streaks.current_streak} / {stats.streaks.longest_streak}</h3>
                      <p>Streak (Curr / Max)</p>
                    </div>
                  </div>
                  <div className="glass-card stat-card">
                    <div className="stat-card-icon"><CheckCircle size={24} /></div>
                    <div className="stat-card-info">
                      <h3>{stats.completed_habits_percentage}%</h3>
                      <p>Habits Tracked</p>
                    </div>
                  </div>
                </div>
              )}

              {/* Study Heatmap */}
              <div className="glass-card heatmap-card">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <h3 style={{ fontSize: '1.1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                    <Calendar size={18} style={{ color: 'var(--accent-secondary)' }} /> Learning Streak Grid
                  </h3>
                  <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Past 53 weeks activity</span>
                </div>
                
                <div className="heatmap-grid">
                  {Array.from({ length: 371 }).map((_, idx) => {
                    // Calculate a deterministic representation of activity for demo
                    // Mock levels based on logged session timestamps
                    const dayOffset = 370 - idx;
                    const dateObj = new Date();
                    dateObj.setDate(dateObj.getDate() - dayOffset);
                    const dateStr = dateObj.toISOString().split('T')[0];
                    
                    // Count sessions logged on this day
                    const daySessions = sessions.filter(s => s.timestamp.split('T')[0] === dateStr);
                    let level = 0;
                    if (daySessions.length > 0) {
                      const totalMins = daySessions.reduce((acc, s) => acc + s.duration_minutes, 0);
                      if (totalMins < 20) level = 1;
                      else if (totalMins < 45) level = 2;
                      else if (totalMins < 90) level = 3;
                      else level = 4;
                    }
                    
                    return (
                      <div 
                        key={idx} 
                        className={`heatmap-day level-${level}`}
                        data-tooltip={`${dateStr}: ${daySessions.length} session(s) logged`}
                      />
                    );
                  })}
                </div>
                <div style={{ display: 'flex', justifyContent: 'flex-end', alignItems: 'center', gap: '0.4rem', marginTop: '0.75rem', fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                  <span>Less</span>
                  <div style={{ width: '10px', height: '10px', background: '#12131a', borderRadius: '2px' }}></div>
                  <div style={{ width: '10px', height: '10px', background: '#062f2c', borderRadius: '2px' }}></div>
                  <div style={{ width: '10px', height: '10px', background: '#0d5c54', borderRadius: '2px' }}></div>
                  <div style={{ width: '10px', height: '10px', background: '#148c80', borderRadius: '2px' }}></div>
                  <div style={{ width: '10px', height: '10px', background: '#14b8a6', borderRadius: '2px' }}></div>
                  <span>More</span>
                </div>
              </div>

              {/* Study Logs Timeline */}
              <div className="glass-card">
                <h3 style={{ fontSize: '1.1rem', marginBottom: '1.25rem' }}>Recent Study Logs</h3>
                {sessions.length === 0 ? (
                  <div className="empty-state">
                    <Clock size={36} />
                    <h4>No logged sessions</h4>
                    <p>Start learning to log your very first micro-session.</p>
                  </div>
                ) : (
                  <div className="timeline">
                    {sessions.slice(0, 10).map((session) => (
                      <div key={session.id} className="timeline-item">
                        <div className="timeline-icon-wrapper">
                          <CheckCircle size={18} />
                        </div>
                        <div className="timeline-content">
                          <div className="timeline-header">
                            <div>
                              <span className="timeline-title">{session.topic}</span>
                              <span className="timeline-session-badge">{session.duration_minutes} mins</span>
                            </div>
                            <span className="timeline-meta">{new Date(session.timestamp).toLocaleDateString()}</span>
                          </div>
                          {session.notes && <p className="timeline-notes">{session.notes}</p>}
                          {session.rating && (
                            <div style={{ display: 'flex', gap: '0.2rem', marginTop: '0.5rem', fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                              <span>Self Rating: <strong>{session.rating}/5</strong></span>
                            </div>
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>

            {/* Sidebar Suggestions & Cards summary */}
            <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
              {/* AI suggestion panel */}
              {aiSuggestion && (
                <div className="glass-card ai-suggestion-box">
                  <div className="ai-header">
                    <Sparkles size={18} />
                    <span>AI Loop Suggestion</span>
                  </div>
                  <h4 className="ai-topic-title">{aiSuggestion.topic}</h4>
                  <div className="habit-badge badge-programming" style={{ 
                    background: aiSuggestion.category === 'programming' ? 'rgba(59, 130, 246, 0.15)' :
                                aiSuggestion.category === 'language' ? 'rgba(16, 185, 129, 0.15)' :
                                aiSuggestion.category === 'design' ? 'rgba(236, 72, 153, 0.15)' : 'rgba(139, 92, 246, 0.15)',
                    color: aiSuggestion.category === 'programming' ? '#60a5fa' :
                           aiSuggestion.category === 'language' ? '#34d399' :
                           aiSuggestion.category === 'design' ? '#f472b6' : '#a78bfa'
                  }}>
                    {aiSuggestion.category}
                  </div>
                  <p className="ai-reason">{aiSuggestion.reason}</p>
                  
                  <button onClick={() => {
                    setNewSession({ ...newSession, topic: aiSuggestion.topic, duration_minutes: aiSuggestion.estimated_minutes });
                    setIsSessionLoggerOpen(true);
                  }} className="btn btn-primary" style={{ width: '100%' }}>
                    Start Session ({aiSuggestion.estimated_minutes}m)
                  </button>
                </div>
              )}

              {/* Flashcard Box Summary */}
              <div className="glass-card">
                <h3 style={{ fontSize: '1.1rem', marginBottom: '0.75rem', display: 'flex', justifyItems: 'center', gap: '0.5rem' }}>
                  <Sparkles size={18} style={{ color: 'var(--accent-warm)' }} /> Spaced Reviews
                </h3>
                <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '1.25rem' }}>
                  Solidify your knowledge using the SM-2 algorithm.
                </p>
                <div style={{ background: 'var(--bg-secondary)', padding: '1rem', borderRadius: '10px', border: '1px solid var(--glass-border)', display: 'flex', justifyContent: 'space-around', textAlign: 'center', marginBottom: '1.25rem' }}>
                  <div>
                    <div style={{ fontSize: '1.5rem', fontWeight: '800', color: 'var(--accent-warm)' }}>{dueCards.length}</div>
                    <div style={{ fontSize: '0.7rem', textTransform: 'uppercase', color: 'var(--text-muted)' }}>Due Today</div>
                  </div>
                  <div>
                    <div style={{ fontSize: '1.5rem', fontWeight: '800' }}>{allCards.length}</div>
                    <div style={{ fontSize: '0.7rem', textTransform: 'uppercase', color: 'var(--text-muted)' }}>Total Cards</div>
                  </div>
                </div>
                
                {dueCards.length > 0 ? (
                  <button onClick={() => setActiveTab("flashcards")} className="btn btn-secondary" style={{ width: '100%' }}>
                    Review Cards Now
                  </button>
                ) : (
                  <div style={{ textTransform: 'uppercase', fontSize: '0.7rem', letterSpacing: '0.05em', color: 'var(--accent-secondary)', fontWeight: 'bold', textAlign: 'center' }}>
                    ✓ Clean review stack!
                  </div>
                )}
              </div>
            </div>
          </div>
        )}

        {/* TAB 2: HABITS */}
        {!loading && activeTab === "habits" && (
          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
              <div>
                <h2>Learning Habits</h2>
                <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>Establish goals, schedules, and estimates to loop through study topics.</p>
              </div>
              <button onClick={() => setIsHabitModalOpen(true)} className="btn btn-primary">
                <Plus size={18} /> Add Habit
              </button>
            </div>

            {habits.length === 0 ? (
              <div className="empty-state">
                <Folder size={48} />
                <h4>No habits established</h4>
                <p>Define a topic you want to master by creating your first daily or weekly habit.</p>
                <button onClick={() => setIsHabitModalOpen(true)} className="btn btn-primary" style={{ marginTop: '1rem' }}>
                  Create Habit
                </button>
              </div>
            ) : (
              <div className="habits-grid">
                {habits.map((habit) => (
                  <div key={habit.id} className="glass-card habit-card">
                    <div>
                      <div className={`habit-badge badge-${habit.category.replace(/\s+/g, '')}`}>
                        {habit.category}
                      </div>
                      <h3 className="habit-topic">{habit.topic}</h3>
                      <div className="habit-details">
                        <div className="habit-meta-row">
                          <Clock size={14} />
                          <span>Estimate: <strong>{habit.estimated_minutes} mins</strong></span>
                        </div>
                        <div className="habit-meta-row">
                          <CheckCircle size={14} />
                          <span>Frequency: <strong style={{ textTransform: 'capitalize' }}>{habit.frequency}</strong></span>
                        </div>
                        <div className="habit-meta-row">
                          <Calendar size={14} />
                          <span>Starts: {habit.start_date}</span>
                        </div>
                      </div>
                    </div>
                    
                    <div className="habit-actions">
                      <button 
                        onClick={() => {
                          setNewSession({ ...newSession, topic: habit.topic, duration_minutes: habit.estimated_minutes, habit_id: habit.id });
                          setIsSessionLoggerOpen(true);
                        }} 
                        className="btn btn-primary btn-sm"
                      >
                        Study
                      </button>
                      <button 
                        onClick={() => handleDeleteHabit(habit.id)}
                        className="btn btn-danger btn-icon btn-sm"
                        style={{ width: '32px', height: '32px' }}
                      >
                        <Trash2 size={14} />
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* TAB 3: SPACED REPETITION FLASHCARDS */}
        {!loading && activeTab === "flashcards" && (
          <div className="flashcards-container">
            <h2 style={{ textAlign: 'center', marginBottom: '0.5rem' }}>Spaced Repetition reviews</h2>
            <p style={{ textAlign: 'center', color: 'var(--text-secondary)', fontSize: '0.9rem', marginBottom: '2rem' }}>
              Evaluate your memory. Cards are rescheduled dynamically based on rating using the SM-2 algorithm.
            </p>

            {dueCards.length === 0 ? (
              <div className="glass-card" style={{ textAlign: 'center', padding: '3rem' }}>
                <CheckCircle size={48} style={{ color: 'var(--accent-secondary)', marginBottom: '1rem' }} />
                <h3>Review Deck is Clear!</h3>
                <p style={{ color: 'var(--text-secondary)', marginTop: '0.5rem', marginBottom: '1.5rem' }}>
                  You have reviewed all due cards. Add notes to new study sessions to automatically generate more flashcards!
                </p>
                
                <h4 style={{ fontSize: '0.95rem', borderTop: '1px solid var(--glass-border)', paddingTop: '1.5rem', color: 'var(--text-primary)' }}>
                  All Flashcards ({allCards.length})
                </h4>
                {allCards.length > 0 && (
                  <div style={{ marginTop: '1rem', display: 'flex', flexDirection: 'column', gap: '0.5rem', textAlign: 'left' }}>
                    {allCards.map(c => (
                      <div key={c.id} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '0.6rem', background: 'var(--bg-secondary)', border: '1px solid var(--glass-border)', borderRadius: '6px' }}>
                        <div>
                          <span style={{ fontSize: '0.8rem', fontWeight: 'bold', marginRight: '0.5rem', color: 'var(--accent-primary)' }}>{c.topic}</span>
                          <span style={{ fontSize: '0.85rem' }}>Q: {c.front}</span>
                        </div>
                        <button onClick={() => handleDeleteCard(c.id)} className="btn btn-danger btn-icon" style={{ width: '28px', height: '28px', border: 'none' }}>
                          <Trash2 size={12} />
                        </button>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            ) : (
              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '0.75rem' }}>
                  <span>Reviewing card <strong>{reviewIndex + 1}</strong> of <strong>{dueCards.length}</strong></span>
                  <span>Ease Factor: <strong>{dueCards[reviewIndex].easiness}</strong></span>
                </div>
                
                <div 
                  className={`flashcard-card-3d ${isCardFlipped ? 'flipped' : ''}`}
                  onClick={() => setIsCardFlipped(!isCardFlipped)}
                >
                  <div className="flashcard-inner">
                    {/* Front */}
                    <div className="flashcard-face flashcard-front">
                      <span className="flashcard-topic-label">{dueCards[reviewIndex].topic}</span>
                      <div className="flashcard-text">{dueCards[reviewIndex].front}</div>
                      <span className="flashcard-hint">Click card to reveal answer</span>
                    </div>
                    {/* Back */}
                    <div className="flashcard-face flashcard-back">
                      <span className="flashcard-topic-label">{dueCards[reviewIndex].topic}</span>
                      <div className="flashcard-text" style={{ fontSize: '1.2rem', fontWeight: '500' }}>
                        {dueCards[reviewIndex].back}
                      </div>
                      <span className="flashcard-hint">Select a self-evaluation score below</span>
                    </div>
                  </div>
                </div>

                {isCardFlipped && (
                  <div className="review-ratings">
                    <p style={{ fontSize: '0.85rem', fontWeight: '600', color: 'var(--text-secondary)' }}>How well did you recall this?</p>
                    <div className="ratings-buttons-row">
                      <button onClick={() => handleReviewCard(0)} className="rating-btn r-0" title="Blackout">
                        <span className="rating-score">0</span>
                        <span className="rating-label">Forget</span>
                      </button>
                      <button onClick={() => handleReviewCard(1)} className="rating-btn r-1" title="Incorrect, easy to recall">
                        <span className="rating-score">1</span>
                        <span className="rating-label">Wrong</span>
                      </button>
                      <button onClick={() => handleReviewCard(2)} className="rating-btn r-2" title="Incorrect, but familiar">
                        <span className="rating-score">2</span>
                        <span className="rating-label">Close</span>
                      </button>
                      <button onClick={() => handleReviewCard(3)} className="rating-btn r-3" title="Correct, serious difficulty">
                        <span className="rating-score">3</span>
                        <span className="rating-label">Hard</span>
                      </button>
                      <button onClick={() => handleReviewCard(4)} className="rating-btn r-4" title="Correct, slight hesitation">
                        <span className="rating-score">4</span>
                        <span className="rating-label">Good</span>
                      </button>
                      <button onClick={() => handleReviewCard(5)} className="rating-btn r-5" title="Perfect recall">
                        <span className="rating-score">5</span>
                        <span className="rating-label">Easy</span>
                      </button>
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>
        )}

        {/* TAB 4: BOOKMARKS */}
        {!loading && activeTab === "bookmarks" && (
          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
              <div>
                <h2>Learning Bookmarks</h2>
                <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>Keep track of YouTube videos, documentations, or articles linked to study topics.</p>
              </div>
              <button onClick={() => setIsBookmarkModalOpen(true)} className="btn btn-primary">
                <Plus size={18} /> Add Bookmark
              </button>
            </div>

            {bookmarks.length === 0 ? (
              <div className="empty-state">
                <BookMarked size={48} />
                <h4>No bookmarks saved</h4>
                <p>Bookmark reference materials to study them in future micro-sessions.</p>
                <button onClick={() => setIsBookmarkModalOpen(true)} className="btn btn-primary" style={{ marginTop: '1rem' }}>
                  Add Bookmark
                </button>
              </div>
            ) : (
              <div className="bookmarks-grid">
                {bookmarks.map((b) => (
                  <div key={b.id} className={`glass-card bookmark-card ${b.is_completed ? 'completed' : ''} ${b.type}`}>
                    <div className="bookmark-info">
                      <div className="bookmark-icon-box">
                        {b.type === "youtube" ? <Youtube size={20} /> : <FileText size={20} />}
                      </div>
                      <div className="bookmark-text">
                        <h4 className="bookmark-title" title={b.title}>{b.title}</h4>
                        <a href={b.url} target="_blank" rel="noreferrer" className="bookmark-url">{b.url}</a>
                      </div>
                    </div>
                    
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                      {b.is_completed ? (
                        <span className="bookmark-completed-badge">Studied</span>
                      ) : (
                        <button 
                          onClick={() => {
                            setNewSession({ ...newSession, topic: b.title, notes: `Studied from bookmark: ${b.url}\n\nQ: Key concept studied?\nA: \n\n`, bookmark_id: b.id });
                            setIsSessionLoggerOpen(true);
                          }}
                          className="btn btn-primary btn-sm"
                          style={{ padding: '0.3rem 0.6rem', fontSize: '0.7rem' }}
                        >
                          Log session
                        </button>
                      )}
                      <button onClick={() => handleDeleteBookmark(b.id)} className="btn btn-danger btn-icon btn-sm" style={{ width: '32px', height: '32px' }}>
                        <Trash2 size={14} />
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* TAB 5: ANALYTICS */}
        {!loading && activeTab === "analytics" && (
          <div>
            <h2 style={{ marginBottom: '1.5rem' }}>Learning Analytics</h2>
            
            {sessions.length === 0 ? (
              <div className="empty-state">
                <BarChart2 size={48} />
                <h4>No analytics available yet</h4>
                <p>Log a few study sessions to see peak hours, retention rates, and category distribution.</p>
              </div>
            ) : (
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '2rem' }}>
                {/* Category Split Ring (SVG Chart) */}
                <div className="glass-card" style={{ display: 'flex', flexDirection: 'column', justifyItems: 'center' }}>
                  <h3 style={{ fontSize: '1.1rem', marginBottom: '1.5rem' }}>Category Split (Hours)</h3>
                  <div className="svg-chart-container">
                    <svg width="200" height="200" viewBox="0 0 200 200">
                      {/* Generates a simple beautiful segmented SVG ring */}
                      {(() => {
                        let accumPercent = 0;
                        const validCategories = stats?.category_split.filter(c => c.hours > 0) || [];
                        const totalHours = validCategories.reduce((acc, c) => acc + c.hours, 0);
                        
                        if (totalHours === 0) {
                          return <circle cx="100" cy="100" r="70" fill="none" stroke="var(--bg-tertiary)" strokeWidth="15" />;
                        }

                        return validCategories.map((c, i) => {
                          const percent = c.hours / totalHours;
                          const r = 70;
                          const circ = 2 * Math.PI * r;
                          const strokeDash = percent * circ;
                          const strokeOffset = circ - (accumPercent * circ) + (circ * 0.25); // shift starting position to top
                          accumPercent += percent;
                          
                          const color = c.category === 'programming' ? 'var(--cat-programming)' :
                                        c.category === 'language' ? 'var(--cat-language)' :
                                        c.category === 'design' ? 'var(--cat-design)' :
                                        c.category === 'soft skills' ? 'var(--cat-softskills)' : 'var(--cat-other)';
                                        
                          return (
                            <circle 
                              key={i}
                              cx="100" 
                              cy="100" 
                              r={r} 
                              fill="none" 
                              stroke={color} 
                              strokeWidth="15" 
                              strokeDasharray={`${strokeDash} ${circ - strokeDash}`}
                              strokeDashoffset={strokeOffset}
                              strokeLinecap="round"
                              style={{ transition: 'stroke-dashoffset 1s ease' }}
                            />
                          );
                        });
                      })()}
                    </svg>
                    <div className="svg-donut-text">
                      <span className="svg-donut-val">{stats?.total_hours || 0}h</span>
                      <span className="svg-donut-label">Total Time</span>
                    </div>
                  </div>

                  <div className="custom-chart-legend">
                    {stats?.category_split.map((c, idx) => (
                      <div key={idx} className="legend-item">
                        <div className={`legend-dot dot-${c.category.replace(/\s+/g, '')}`}></div>
                        <span>{c.category} ({c.hours}h)</span>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Best study times card */}
                <div className="glass-card" style={{ display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
                  <div>
                    <h3 style={{ fontSize: '1.1rem', marginBottom: '1.5rem' }}>Peak Performance Analytics</h3>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
                      <div style={{ background: 'var(--bg-secondary)', padding: '1.25rem', borderRadius: '10px', border: '1px solid var(--glass-border)' }}>
                        <span style={{ fontSize: '0.75rem', textTransform: 'uppercase', color: 'var(--text-muted)', fontWeight: '600' }}>Best Studying Day</span>
                        <h4 style={{ fontSize: '1.5rem', fontWeight: '800', color: 'var(--accent-secondary)', marginTop: '0.25rem' }}>
                          {stats?.best_time.best_day}
                        </h4>
                        <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginTop: '0.2rem' }}>Day with the highest logged frequency</p>
                      </div>
                      
                      <div style={{ background: 'var(--bg-secondary)', padding: '1.25rem', borderRadius: '10px', border: '1px solid var(--glass-border)' }}>
                        <span style={{ fontSize: '0.75rem', textTransform: 'uppercase', color: 'var(--text-muted)', fontWeight: '600' }}>Peak Study Hour</span>
                        <h4 style={{ fontSize: '1.5rem', fontWeight: '800', color: 'var(--accent-primary)', marginTop: '0.25rem' }}>
                          {stats?.best_time.best_hour}
                        </h4>
                        <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginTop: '0.2rem' }}>Hour interval with maximum focus sessions</p>
                      </div>
                    </div>
                  </div>
                  
                  <div style={{ background: 'var(--accent-primary-glow)', border: '1px solid rgba(99, 102, 241, 0.2)', padding: '1rem', borderRadius: '8px', display: 'flex', alignItems: 'center', gap: '0.75rem', marginTop: '1.5rem' }}>
                    <Flame size={20} style={{ color: 'var(--accent-primary)' }} />
                    <span style={{ fontSize: '0.85rem', color: 'var(--text-primary)', lineHeight: '1.4' }}>
                      You are most productive on <strong>{stats?.best_time.best_day}s</strong>! Focus on planning your complex sessions for these peak times.
                    </span>
                  </div>
                </div>

                {/* Spaced Repetition Retention score */}
                <div className="glass-card" style={{ display: 'flex', flexDirection: 'column', justifyItems: 'center', textAlign: 'center' }}>
                  <h3 style={{ fontSize: '1.1rem', marginBottom: '1.5rem', textAlign: 'left' }}>Retention Score</h3>
                  <div style={{ position: 'relative', width: '150px', height: '150px', margin: '0 auto 1.5rem auto' }}>
                    <svg width="150" height="150" viewBox="0 0 150 150">
                      <circle cx="75" cy="75" r="60" fill="none" stroke="var(--bg-tertiary)" strokeWidth="10" />
                      <circle 
                        cx="75" 
                        cy="75" 
                        r="60" 
                        fill="none" 
                        stroke="var(--accent-warm)" 
                        strokeWidth="10" 
                        strokeDasharray={`${2 * Math.PI * 60}`}
                        strokeDashoffset={`${2 * Math.PI * 60 * (1 - (stats?.retention_score || 100) / 100)}`}
                        strokeLinecap="round"
                        transform="rotate(-90 75 75)"
                        style={{ transition: 'stroke-dashoffset 1s ease' }}
                      />
                    </svg>
                    <div style={{ position: 'absolute', top: 0, left: 0, right: 0, bottom: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }}>
                      <span style={{ fontSize: '1.8rem', fontWeight: '800', color: 'var(--accent-warm)' }}>{stats?.retention_score || 0}%</span>
                      <span style={{ fontSize: '0.65rem', textTransform: 'uppercase', color: 'var(--text-muted)' }}>Memory Score</span>
                    </div>
                  </div>
                  <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', lineHeight: '1.5', padding: '0 1rem' }}>
                    Calculated based on your average easiness rating from spaced reviews. Consistent 4-5 ratings raise your memory retention score.
                  </p>
                </div>
              </div>
            )}
          </div>
        )}
      </main>

      {/* FOOTER */}
      <footer style={{ borderTop: '1px solid var(--glass-border)', padding: '1.5rem', textAlign: 'center', fontSize: '0.8rem', color: 'var(--text-muted)' }}>
        LearnLoop Habit Tracker &copy; 2026. Made with Vanilla CSS, FastAPI, and SQLite.
      </footer>

      {/* MODAL 1: ADD HABIT */}
      {isHabitModalOpen && (
        <div className="modal-overlay" onClick={() => setIsHabitModalOpen(false)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h3>Create Habit</h3>
              <button className="btn btn-secondary btn-icon" onClick={() => setIsHabitModalOpen(false)} style={{ border: 'none', background: 'none' }}>✕</button>
            </div>
            
            <form onSubmit={handleCreateHabit}>
              <div className="form-group">
                <label>Habit Topic</label>
                <input 
                  type="text" 
                  className="form-input" 
                  placeholder="e.g. React Hooks, Spanish Vocabulary"
                  value={newHabit.topic}
                  onChange={(e) => setNewHabit({ ...newHabit, topic: e.target.value })}
                  required 
                />
              </div>
              
              <div className="form-row">
                <div className="form-group">
                  <label>Frequency</label>
                  <select 
                    className="form-input"
                    value={newHabit.frequency}
                    onChange={(e) => setNewHabit({ ...newHabit, frequency: e.target.value })}
                  >
                    <option value="daily">Daily</option>
                    <option value="weekly">Weekly</option>
                  </select>
                </div>
                
                <div className="form-group">
                  <label>Estimate (minutes)</label>
                  <input 
                    type="number" 
                    className="form-input"
                    min="5" 
                    max="180" 
                    value={newHabit.estimated_minutes}
                    onChange={(e) => setNewHabit({ ...newHabit, estimated_minutes: e.target.value })}
                    required
                  />
                </div>
              </div>
              
              <div className="form-row">
                <div className="form-group">
                  <label>Category</label>
                  <select 
                    className="form-input"
                    value={newHabit.category}
                    onChange={(e) => setNewHabit({ ...newHabit, category: e.target.value })}
                  >
                    <option value="programming">Programming</option>
                    <option value="language">Language</option>
                    <option value="design">Design</option>
                    <option value="soft skills">Soft Skills</option>
                    <option value="other">Other</option>
                  </select>
                </div>
                
                <div className="form-group">
                  <label>Start Date</label>
                  <input 
                    type="date" 
                    className="form-input"
                    value={newHabit.start_date}
                    onChange={(e) => setNewHabit({ ...newHabit, start_date: e.target.value })}
                    required
                  />
                </div>
              </div>

              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '0.75rem', marginTop: '1.5rem' }}>
                <button type="button" className="btn btn-secondary" onClick={() => setIsHabitModalOpen(false)}>Cancel</button>
                <button type="submit" className="btn btn-primary">Create Habit</button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* MODAL 2: LOG STUDY SESSION */}
      {isSessionLoggerOpen && (
        <div className="modal-overlay" onClick={() => setIsSessionLoggerOpen(false)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()} style={{ maxWidth: '600px' }}>
            <div className="modal-header">
              <h3>Log Study Session</h3>
              <button className="btn btn-secondary btn-icon" onClick={() => setIsSessionLoggerOpen(false)} style={{ border: 'none', background: 'none' }}>✕</button>
            </div>
            
            <form onSubmit={handleCreateSession}>
              <div className="form-row">
                <div className="form-group">
                  <label>Topic studied</label>
                  <input 
                    type="text" 
                    className="form-input" 
                    placeholder="e.g. React Hooks"
                    value={newSession.topic}
                    onChange={(e) => setNewSession({ ...newSession, topic: e.target.value })}
                    required 
                  />
                </div>
                
                <div className="form-group">
                  <label>Duration (minutes)</label>
                  <input 
                    type="number" 
                    className="form-input"
                    min="1" 
                    value={newSession.duration_minutes}
                    onChange={(e) => setNewSession({ ...newSession, duration_minutes: e.target.value })}
                    required
                  />
                </div>
              </div>

              <div className="form-row">
                <div className="form-group">
                  <label>Tie to Habit</label>
                  <select 
                    className="form-input"
                    value={newSession.habit_id}
                    onChange={(e) => {
                      const hId = e.target.value;
                      const selectedHabit = habits.find(h => h.id === parseInt(hId));
                      setNewSession({ 
                        ...newSession, 
                        habit_id: hId, 
                        topic: selectedHabit ? selectedHabit.topic : newSession.topic 
                      });
                    }}
                  >
                    <option value="">-- None (Self Study) --</option>
                    {habits.map(h => (
                      <option key={h.id} value={h.id}>{h.topic} ({h.category})</option>
                    ))}
                  </select>
                </div>

                <div className="form-group">
                  <label>Link Bookmark</label>
                  <select 
                    className="form-input"
                    value={newSession.bookmark_id}
                    onChange={(e) => {
                      const bId = e.target.value;
                      const selectedBm = bookmarks.find(b => b.id === parseInt(bId));
                      setNewSession({ 
                        ...newSession, 
                        bookmark_id: bId,
                        topic: selectedBm ? selectedBm.title : newSession.topic
                      });
                    }}
                  >
                    <option value="">-- None --</option>
                    {bookmarks.filter(b => !b.is_completed).map(b => (
                      <option key={b.id} value={b.id}>[{b.type.toUpperCase()}] {b.title}</option>
                    ))}
                  </select>
                </div>
              </div>

              <div className="form-group">
                <label>
                  Study Notes & Details 
                  <span style={{ color: 'var(--accent-primary)', fontSize: '0.75rem', marginLeft: '0.5rem', fontWeight: 'bold' }}>
                    ★ AI generates flashcards from notes using formats: Concept: Definition OR Q: Question / A: Answer
                  </span>
                </label>
                <textarea 
                  className="form-input" 
                  rows="5"
                  placeholder={`Write details or concepts here to auto-generate review flashcards.\n\ne.g.,\nClosure: A function having access to its parent scope.\nQ: What are React hooks?\nA: Functions that let you hook into React state.`}
                  value={newSession.notes}
                  onChange={(e) => setNewSession({ ...newSession, notes: e.target.value })}
                  style={{ resize: 'vertical', fontFamily: 'monospace', fontSize: '0.85rem' }}
                />
              </div>

              <div className="form-group">
                <label>Self Rating (Memory / Retention)</label>
                <select 
                  className="form-input"
                  value={newSession.rating}
                  onChange={(e) => setNewSession({ ...newSession, rating: e.target.value })}
                >
                  <option value="5">5 - Excellent (Perfect Recall)</option>
                  <option value="4">4 - Good (Hesitant Recall)</option>
                  <option value="3">3 - Fair (Familiar but difficult)</option>
                  <option value="2">2 - Poor (Incorrect but remembered answer)</option>
                  <option value="1">1 - Blackout (No recall)</option>
                </select>
              </div>

              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '0.75rem', marginTop: '1.5rem' }}>
                <button type="button" className="btn btn-secondary" onClick={() => setIsSessionLoggerOpen(false)}>Cancel</button>
                <button type="submit" className="btn btn-primary" disabled={aiGenerating}>
                  {aiGenerating ? "Generating Cards..." : "Log Session"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* MODAL 3: ADD BOOKMARK */}
      {isBookmarkModalOpen && (
        <div className="modal-overlay" onClick={() => setIsBookmarkModalOpen(false)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h3>Add Learning Bookmark</h3>
              <button className="btn btn-secondary btn-icon" onClick={() => setIsBookmarkModalOpen(false)} style={{ border: 'none', background: 'none' }}>✕</button>
            </div>
            
            <form onSubmit={handleCreateBookmark}>
              <div className="form-group">
                <label>Reference Title</label>
                <input 
                  type="text" 
                  className="form-input" 
                  placeholder="e.g. Learn Closures in 10 Minutes"
                  value={newBookmark.title}
                  onChange={(e) => setNewBookmark({ ...newBookmark, title: e.target.value })}
                  required 
                />
              </div>

              <div className="form-group">
                <label>URL</label>
                <input 
                  type="url" 
                  className="form-input" 
                  placeholder="https://youtube.com/..."
                  value={newBookmark.url}
                  onChange={(e) => setNewBookmark({ ...newBookmark, url: e.target.value })}
                  required 
                />
              </div>

              <div className="form-group">
                <label>Resource Type</label>
                <select 
                  className="form-input"
                  value={newBookmark.type}
                  onChange={(e) => setNewBookmark({ ...newBookmark, type: e.target.value })}
                >
                  <option value="youtube">YouTube Video</option>
                  <option value="article">Article / Documentation</option>
                  <option value="other">Other Material</option>
                </select>
              </div>

              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '0.75rem', marginTop: '1.5rem' }}>
                <button type="button" className="btn btn-secondary" onClick={() => setIsBookmarkModalOpen(false)}>Cancel</button>
                <button type="submit" className="btn btn-primary">Save Bookmark</button>
              </div>
            </form>
          </div>
        </div>
      )}

    </div>
  );
}

export default App;

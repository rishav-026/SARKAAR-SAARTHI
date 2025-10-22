import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import ChatUI from './components/ChatUI';
import SchemeDetail from './components/SchemeDetail';
import AdminDashboard from './components/AdminDashboard';
import ErrorBoundary from './components/ErrorBoundary';
import './App.css';
import { useAuth } from './hooks/useAuth';

function App() {
  return (
    <ErrorBoundary>
      <BrowserRouter>
        <div className="app">
          <Header />
          <main className="app-main">
            <Routes>
              <Route path="/" element={<ChatUI />} />
              <Route path="/scheme/:id" element={<SchemeDetail />} />
              <Route
                path="/admin"
                element={
                  <ProtectedRoute>
                    <AdminDashboard />
                  </ProtectedRoute>
                }
              />
              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
          </main>
          <Footer />
        </div>
      </BrowserRouter>
    </ErrorBoundary>
  );
}

function Header() {
  const { user, logout } = useAuth();

  return (
    <header className="app-header bg-gradient-to-r from-blue-600 to-blue-700 text-white shadow-lg">
      <div className="max-w-7xl mx-auto px-4 py-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <h1 className="text-2xl font-bold">🇮🇳 Sarkaar Saathi</h1>
          <span className="text-sm opacity-90 hidden md:inline">सरकार साथी</span>
        </div>

        <nav className="flex items-center gap-4">
          <a href="/" className="nav-link hover:bg-white/20 px-3 py-2 rounded transition">
            Home
          </a>
          {user && user.is_admin && (
            <a href="/admin" className="nav-link hover:bg-white/20 px-3 py-2 rounded transition">
              Admin
            </a>
          )}
          {user ? (
            <div className="flex items-center gap-3">
              <span className="text-sm hidden md:inline">{user.full_name}</span>
              <button
                onClick={logout}
                className="bg-white/20 hover:bg-white/30 px-4 py-2 rounded transition text-sm"
              >
                Logout
              </button>
            </div>
          ) : null}
        </nav>
      </div>
    </header>
  );
}

function Footer() {
  return (
    <footer className="app-footer bg-gray-900 text-white py-6">
      <div className="max-w-7xl mx-auto px-4 text-center">
        <p className="text-sm">
          © 2025 Sarkaar Saathi. Made with ❤️ for Indian Citizens.
        </p>
        <p className="text-xs mt-2 opacity-75">
          Powered by AI • Multilingual Support • Privacy First
        </p>
      </div>
    </footer>
  );
}

function ProtectedRoute({ children }) {
  const { user } = useAuth();

  if (!user) {
    return <Navigate to="/" replace />;
  }

  if (!user.is_admin) {
    return <Navigate to="/" replace />;
  }

  return children;
}

export default App;

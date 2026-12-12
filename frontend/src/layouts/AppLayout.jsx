import { useState } from 'react'
import { NavLink, Outlet, useNavigate } from 'react-router-dom'
import Icon from '../components/Icon'
import Logo from '../components/Logo'
import ThemeToggle from '../components/ThemeToggle'
import Button from '../components/ui/Button'
import { useAuth } from '../hooks/useAuth'

const NAV_ITEMS = [
  { to: '/dashboard', label: 'Dashboard', icon: 'grid' },
  { to: '/interview/new', label: 'New Interview', icon: 'play' },
  { to: '/history', label: 'History', icon: 'clock' },
  { to: '/analytics', label: 'Analytics', icon: 'chart' },
  { to: '/recommendations', label: 'Recommendations', icon: 'star' },
  { to: '/profile', label: 'Profile', icon: 'user' },
]

function getInitials(name = '') {
  const parts = name.trim().split(/\s+/).filter(Boolean)
  if (parts.length === 0) return '?'
  const first = parts[0][0]
  const last = parts.length > 1 ? parts[parts.length - 1][0] : ''
  return (first + last).toUpperCase()
}

export default function AppLayout() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const [sidebarOpen, setSidebarOpen] = useState(false)

  const closeSidebar = () => setSidebarOpen(false)

  const handleLogout = () => {
    navigate('/')
    logout()
  }

  return (
    <div className="app-shell">
      {sidebarOpen && <div className="sidebar-overlay" onClick={closeSidebar} aria-hidden="true" />}

      <aside className={`sidebar ${sidebarOpen ? 'open' : ''}`.trim()}>
        <div className="sidebar-brand">
          <Logo to="/dashboard" />
        </div>

        <nav className="sidebar-nav" aria-label="Main navigation">
          {NAV_ITEMS.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              onClick={closeSidebar}
              className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`.trim()}
            >
              <Icon name={item.icon} size={18} />
              <span>{item.label}</span>
            </NavLink>
          ))}
        </nav>

        <div className="sidebar-footer">
          <button type="button" className="nav-link nav-button" onClick={handleLogout}>
            <Icon name="logout" size={18} />
            <span>Log out</span>
          </button>
        </div>
      </aside>

      <div className="app-main">
        <header className="topbar">
          <button
            type="button"
            className="icon-btn menu-btn"
            onClick={() => setSidebarOpen(true)}
            aria-label="Open navigation menu"
          >
            <Icon name="menu" />
          </button>

          <div className="topbar-spacer" />

          <ThemeToggle />

          <div className="user-chip">
            <span className="avatar">{getInitials(user?.full_name)}</span>
            <span className="user-name">{user?.full_name}</span>
          </div>

          <Button variant="ghost" size="sm" className="topbar-logout" onClick={handleLogout}>
            Log out
          </Button>
        </header>

        <main className="page-content">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
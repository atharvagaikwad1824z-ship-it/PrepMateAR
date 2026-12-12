import { Routes, Route } from 'react-router-dom'
import ProtectedRoute from './components/ProtectedRoute'
import PublicOnlyRoute from './components/PublicOnlyRoute'
import AppLayout from './layouts/AppLayout'
import LandingPage from './pages/LandingPage'
import LoginPage from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import DashboardPage from './pages/DashboardPage'
import ComingSoonPage from './pages/ComingSoonPage'
import NotFoundPage from './pages/NotFoundPage'

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<LandingPage />} />

      {/* Only for logged-out visitors */}
      <Route element={<PublicOnlyRoute />}>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
      </Route>

      {/* Only for logged-in users, shown inside the sidebar layout */}
      <Route element={<ProtectedRoute />}>
        <Route element={<AppLayout />}>
          <Route path="/dashboard" element={<DashboardPage />} />
          <Route
            path="/interview/new"
            element={
              <ComingSoonPage
                title="New Interview"
                phase="Phase 5"
                description="Choose your job role, topic, difficulty, number of questions and interview type."
              />
            }
          />
          <Route
            path="/history"
            element={
              <ComingSoonPage
                title="Interview History"
                phase="Phase 9"
                description="Review every past attempt, open detailed reports and compare sessions."
              />
            }
          />
          <Route
            path="/analytics"
            element={
              <ComingSoonPage
                title="Analytics"
                phase="Phase 11"
                description="Charts for your score trend, topic-wise comparison and improvement."
              />
            }
          />
          <Route
            path="/recommendations"
            element={
              <ComingSoonPage
                title="Recommendations"
                phase="Phase 10"
                description="Personalised revision topics and practice sessions based on your weak areas."
              />
            }
          />
          <Route
            path="/profile"
            element={
              <ComingSoonPage
                title="Profile"
                phase="Phase 5"
                description="Edit your name, target role, experience level and preferred topics."
              />
            }
          />
        </Route>
      </Route>

      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  )
}
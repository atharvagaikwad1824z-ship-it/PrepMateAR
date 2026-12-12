import { useState } from 'react'
import { Link } from 'react-router-dom'
import AuthLayout from '../layouts/AuthLayout'
import Alert from '../components/ui/Alert'
import Button from '../components/ui/Button'
import Input from '../components/ui/Input'
import { useAuth } from '../hooks/useAuth'
import { getErrorMessage } from '../utils/errors'

const EMAIL_PATTERN = /^\S+@\S+\.\S+$/

export default function RegisterPage() {
  const { register } = useAuth()

  const [form, setForm] = useState({ fullName: '', email: '', password: '', confirmPassword: '' })
  const [errors, setErrors] = useState({})
  const [serverError, setServerError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  const handleChange = (event) => {
    const { name, value } = event.target
    setForm((current) => ({ ...current, [name]: value }))
    setErrors((current) => ({ ...current, [name]: undefined }))
  }

  // These rules mirror the backend, which still re-checks everything
  const validate = () => {
    const found = {}
    if (form.fullName.trim().length < 2) found.fullName = 'Enter your full name (at least 2 characters)'
    if (!EMAIL_PATTERN.test(form.email.trim())) found.email = 'Enter a valid email address'

    if (form.password.length < 8) {
      found.password = 'Password must be at least 8 characters'
    } else if (form.password.length > 72) {
      found.password = 'Password must be 72 characters or fewer'
    } else if (!/[A-Za-z]/.test(form.password) || !/\d/.test(form.password)) {
      found.password = 'Password must contain at least one letter and one number'
    }

    if (form.confirmPassword !== form.password) found.confirmPassword = 'Passwords do not match'
    return found
  }

  const handleSubmit = async (event) => {
    event.preventDefault()
    setServerError('')

    const found = validate()
    setErrors(found)
    if (Object.keys(found).length > 0) return

    setSubmitting(true)
    try {
      await register({
        fullName: form.fullName.trim(),
        email: form.email.trim(),
        password: form.password,
      })
    } catch (error) {
      setServerError(getErrorMessage(error))
      setSubmitting(false)
    }
  }

  return (
    <AuthLayout
      title="Create your account"
      subtitle="Start practising mock interviews in a minute."
      footer={
        <>
          Already have an account?{' '}
          <Link to="/login" className="link">
            Log in
          </Link>
        </>
      }
    >
      <form onSubmit={handleSubmit} noValidate>
        {serverError && <Alert variant="error">{serverError}</Alert>}

        <Input
          label="Full name"
          name="fullName"
          autoComplete="name"
          placeholder="Atharva Gaikwad"
          value={form.fullName}
          onChange={handleChange}
          error={errors.fullName}
        />
        <Input
          label="Email"
          name="email"
          type="email"
          autoComplete="email"
          placeholder="you@example.com"
          value={form.email}
          onChange={handleChange}
          error={errors.email}
        />
        <Input
          label="Password"
          name="password"
          type="password"
          autoComplete="new-password"
          placeholder="At least 8 characters"
          hint="Use 8+ characters with at least one letter and one number."
          value={form.password}
          onChange={handleChange}
          error={errors.password}
        />
        <Input
          label="Confirm password"
          name="confirmPassword"
          type="password"
          autoComplete="new-password"
          placeholder="Repeat your password"
          value={form.confirmPassword}
          onChange={handleChange}
          error={errors.confirmPassword}
        />

        <Button type="submit" size="lg" className="btn-block" loading={submitting}>
          {submitting ? 'Creating account…' : 'Create account'}
        </Button>
      </form>
    </AuthLayout>
  )
}
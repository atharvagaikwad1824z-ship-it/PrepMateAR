
import { useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import AuthLayout from '../layouts/AuthLayout'
import Alert from '../components/ui/Alert'
import Button from '../components/ui/Button'
import Input from '../components/ui/Input'
import { useAuth } from '../hooks/useAuth'
import { getErrorMessage } from '../utils/errors'

const EMAIL_PATTERN = /^\S+@\S+\.\S+$/

export default function LoginPage() {
  const { login } = useAuth()
  const location = useLocation()
  const redirected = Boolean(location.state?.from)

  const [form, setForm] = useState({
    email: '',
    password: '',
  })

  const [errors, setErrors] = useState({})
  const [serverError, setServerError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  const handleChange = (event) => {
    const { name, value } = event.target

    setForm((current) => ({
      ...current,
      [name]: value,
    }))

    setErrors((current) => ({
      ...current,
      [name]: undefined,
    }))
  }

  const validate = () => {
    const found = {}

    if (!EMAIL_PATTERN.test(form.email.trim())) {
      found.email = 'Enter a valid email address'
    }

    if (!form.password) {
      found.password = 'Enter your password'
    }

    return found
  }

  const handleSubmit = async (event) => {
    event.preventDefault()

    console.log('1. LOGIN FORM SUBMITTED')

    setServerError('')

    const found = validate()

    console.log('2. VALIDATION RESULT:', found)

    setErrors(found)

    if (Object.keys(found).length > 0) {
      console.log('3. VALIDATION FAILED')
      return
    }

    setSubmitting(true)

    try {
      console.log('4. CALLING LOGIN API')

      await login({
        email: form.email.trim(),
        password: form.password,
      })

      console.log('5. LOGIN SUCCESS')

    } catch (error) {
      console.error('LOGIN API ERROR:', error)

      setServerError(getErrorMessage(error))
      setSubmitting(false)
    }
  }

  return (
    <AuthLayout
      title="Welcome back"
      subtitle="Log in to continue your interview practice."
      footer={
        <>
          New to PrepMate?{' '}
          <Link to="/register" className="link">
            Create an account
          </Link>
        </>
      }
    >
      <form onSubmit={handleSubmit} noValidate>
        {redirected && !serverError && (
          <Alert variant="info">
            Please log in to continue.
          </Alert>
        )}

        {serverError && (
          <Alert variant="error">
            {serverError}
          </Alert>
        )}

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
          autoComplete="current-password"
          placeholder="Your password"
          value={form.password}
          onChange={handleChange}
          error={errors.password}
        />

        <Button
          type="submit"
          size="lg"
          className="btn-block"
          loading={submitting}
        >
          {submitting ? 'Logging in…' : 'Log in'}
        </Button>
      </form>
    </AuthLayout>
  )
}

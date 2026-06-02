import React, { useState } from 'react'
import './Login.css'
import { useNavigate } from 'react-router-dom'
import { login, signup } from '../../firebase'

const ACTIVE_USER_KEY = 'streamingUiDemoUser'

const Login = () => {
  const [signState, setSignState] = useState('Sign In');
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [formError, setFormError] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleAuth = async (event) => {
    event.preventDefault();
    setFormError('');

    const normalizedEmail = email.trim().toLowerCase();
    const normalizedName = name.trim();
    const normalizedPassword = password.trim();

    if (!normalizedEmail || !normalizedPassword || (signState === 'Sign Up' && !normalizedName)) {
      setFormError(signState === 'Sign Up'
        ? 'Please enter username, email, and password.'
        : 'Please enter email and password.'
      );
      return;
    }

    try {
      setLoading(true);
      const user = signState === 'Sign Up'
        ? await signup(normalizedName, normalizedEmail, normalizedPassword)
        : await login(normalizedEmail, normalizedPassword);
      localStorage.setItem(ACTIVE_USER_KEY, JSON.stringify(user));
      navigate('/');
    } catch (error) {
      setFormError(error.message);
    } finally {
      setLoading(false);
    }
  }

  const switchSignState = () => {
    setSignState((current) => current === 'Sign In' ? 'Sign Up' : 'Sign In');
    setFormError('');
  }

  return (
    <div className='login demo-login'>
      <button className="login-brand" type="button" onClick={() => navigate('/')}>
        <span>NETFLIX</span>
        <strong>CLONE</strong>
      </button>
      <div className="login-form">
        <p className="demo-label">Firebase authentication</p>
        <h1>{signState}</h1>
        <p className="login-disclaimer">
          This project is an educational Netflix Clone built using React + Vite and is not affiliated with Netflix.
          Use demo credentials only.
        </p>
        <form onSubmit={handleAuth}>
          {signState === 'Sign Up' && (
            <input value={name} onChange={(e)=>{setName(e.target.value)}} type="text" placeholder='Username' />
          )}
          <input value={email} onChange={(e)=>{setEmail(e.target.value)}} type="email" placeholder='Email' />
          <input value={password} onChange={(e)=>{setPassword(e.target.value)}} type="password" placeholder='Password' />
          {formError && <p className="login-error">{formError}</p>}
          <button type='submit' disabled={loading}>{loading ? 'Please wait...' : signState}</button>
        </form>
        <div className="form-help">
          {signState === 'Sign In' ? (
            <p>New to Netflix Clone? <button type="button" onClick={switchSignState}>Sign Up Now</button></p>
          ) : (
            <p>Already have an account? <button type="button" onClick={switchSignState}>Sign In Now</button></p>
          )}
        </div>
      </div>
    </div>
  )
}

export default Login

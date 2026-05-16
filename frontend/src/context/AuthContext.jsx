import { createContext, useContext, useEffect, useMemo, useState } from 'react';

import { api } from '../api/client';

const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const bootstrap = async () => {
      const token = localStorage.getItem('eduguide_token');
      if (!token) {
        setLoading(false);
        return;
      }

      try {
        const currentUser = await api.get('/auth/me');
        setUser(currentUser);
      } catch (error) {
        localStorage.removeItem('eduguide_token');
        setUser(null);
      } finally {
        setLoading(false);
      }
    };

    bootstrap();
  }, []);

  const login = async (email, password) => {
    const result = await api.post('/auth/login', { email, password });
    localStorage.setItem('eduguide_token', result.token);
    setUser(result.user);
    return result;
  };

  const register = async (full_name, email, password) => {
    const result = await api.post('/auth/register', { full_name, email, password });
    localStorage.setItem('eduguide_token', result.token);
    setUser(result.user);
    return result;
  };

  const logout = () => {
    localStorage.removeItem('eduguide_token');
    setUser(null);
  };

  const value = useMemo(
    () => ({
      user,
      loading,
      isAuthenticated: Boolean(user),
      login,
      register,
      logout,
    }),
    [user, loading]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

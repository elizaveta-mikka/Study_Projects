import { useEffect, useState } from 'react';
import axios from 'axios';

const useFetchUser  = (token) => {
  const [user, setUser ] = useState(null);

  useEffect(() => {
    const fetchUser  = async () => {
      if (token) {
        try {
          const response = await axios.get('http://localhost:8000/user/', {
            headers: { Authorization: `Bearer ${token}` },
          });
          setUser (response.data);
          localStorage.setItem('settings_pagination', response.data.settings_pagination);
        } catch (error) {
          console.error('Failed to fetch user data:', error);
        }
      }
    };
    fetchUser ();
  }, [token]);

  return user;
};

export default useFetchUser ;
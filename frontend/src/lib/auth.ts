// frontend/src/lib/auth.ts

// frontend/src/lib/auth.ts
import Cookies from 'js-cookie';

const USER_ID_KEY = 'user_id';

// This function will always return null as the HttpOnly access token is not readable client-side.
export const getToken = (): string | null => {
  return null;
};

export const getUserIdFromToken = (): string | null => {
  const userId = Cookies.get(USER_ID_KEY);
  console.log('getUserIdFromToken - user_id from cookie:', userId);
  return userId || null;
};

export const isAuthenticated = (): boolean => {
  return !!getUserIdFromToken();
};

// NOTE: saveToken and removeToken functions are no longer directly manipulating the access token
// as it is HttpOnly. The user_id cookie is also set/cleared by the backend.
// We will add a client-side remove for user_id cookie for immediate UI updates,
// but the backend logout will be the authoritative action.
export const removeClientSideUserId = () => {
  Cookies.remove(USER_ID_KEY);
};

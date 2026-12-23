import authService from './authService';

const createToken = (payload: Record<string, unknown>) => {
  const encodedPayload = btoa(JSON.stringify(payload)).replace(/=/g, '');
  return `header.${encodedPayload}.signature`;
};

describe('authService', () => {
  beforeEach(() => {
    localStorage.clear();
  });

  it('rejects missing and expired access tokens', () => {
    expect(authService.isAuthenticated()).toBe(false);

    localStorage.setItem('access_token', createToken({ exp: 1 }));

    expect(authService.isAuthenticated()).toBe(false);
  });

  it('reads roles from a valid access token', () => {
    localStorage.setItem(
      'access_token',
      createToken({
        exp: Math.floor(Date.now() / 1000) + 3600,
        roles: ['admin', 'user'],
      })
    );

    expect(authService.getUserRoles()).toEqual(['admin', 'user']);
    expect(authService.hasRole('admin')).toBe(true);
    expect(authService.hasRole('facility_manager')).toBe(false);
  });
});

import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import authService from '../../services/authService';
import Login from './Login';

jest.mock('../../services/authService', () => ({
  __esModule: true,
  default: {
    login: jest.fn(),
  },
}));

const loginMock = authService.login as jest.MockedFunction<typeof authService.login>;

const renderLogin = () =>
  render(
    <MemoryRouter initialEntries={['/login']}>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/dashboard" element={<h1>Dashboard destination</h1>} />
      </Routes>
    </MemoryRouter>
  );

describe('Login integration', () => {
  beforeEach(() => {
    loginMock.mockReset();
  });

  it('navigates to the dashboard after a successful login', async () => {
    loginMock.mockResolvedValue(true);
    renderLogin();

    fireEvent.change(screen.getByLabelText('Username'), {
      target: { value: 'alex' },
    });
    fireEvent.change(screen.getByLabelText('Password'), {
      target: { value: 'secret' },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Sign In' }));

    expect(await screen.findByRole('heading', { name: 'Dashboard destination' })).toBeTruthy();
    expect(loginMock).toHaveBeenCalledWith('alex', 'secret');
  });

  it('displays an error and stays on login when authentication fails', async () => {
    loginMock.mockResolvedValue(false);
    renderLogin();

    fireEvent.change(screen.getByLabelText('Username'), {
      target: { value: 'alex' },
    });
    fireEvent.change(screen.getByLabelText('Password'), {
      target: { value: 'wrong-password' },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Sign In' }));

    expect(await screen.findByText('Invalid username or password')).toBeTruthy();
    expect(screen.queryByRole('heading', { name: 'Dashboard destination' })).toBeNull();
  });
});

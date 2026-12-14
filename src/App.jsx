import { Navigate, Route, Routes } from 'react-router-dom';
import ProtectedRoute from './components/ProtectedRoute';
import AppLayout from './components/AppLayout';
import Login from './pages/Login';
import ChangePassword from './pages/ChangePassword';
import Dashboard from './pages/Dashboard';
import Students from './pages/Students';
import Product from './pages/Product';
import Transactions from './pages/Transactions';
import Purchase from './pages/Purchase';
import Machine from './pages/Machine';
import QR from './pages/QR';
import Kiosk from './pages/Kiosk';

// Connect each URL to its page. Protected routes require an authenticated admin.
export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/kiosk" element={<Kiosk />} />
      <Route
        element={
          <ProtectedRoute>
            <AppLayout />
          </ProtectedRoute>
        }
      >
        <Route index element={<Navigate to="/dashboard" replace />} />
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/change-password" element={<ChangePassword />} />
        <Route path="/students" element={<Students />} />
        <Route path="/product" element={<Product />} />
        <Route path="/machine" element={<Machine />} />
        <Route path="/purchase" element={<Purchase />} />
        <Route path="/qr" element={<QR />} />
        <Route path="/transactions" element={<Transactions />} />
      </Route>
      <Route path="*" element={<Navigate to="/dashboard" replace />} />
    </Routes>
  );
}

import React from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { Layout } from './components/layout/Layout';
import { Dashboard } from './pages/Dashboard';
import { LogInteraction } from './pages/LogInteraction';
import { HCPDirectory } from './pages/HCPDirectory';
import { HCPProfile } from './pages/HCPProfile';
import { InteractionDetail } from './pages/InteractionDetail';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<Dashboard />} />
          <Route path="log-interaction" element={<LogInteraction />} />
          <Route path="hcps" element={<HCPDirectory />} />
          <Route path="hcps/:id" element={<HCPProfile />} />
          <Route path="interactions/:id" element={<InteractionDetail />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

export default App;

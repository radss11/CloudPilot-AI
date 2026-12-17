import React from 'react';
import ReactDOM from 'react-dom/client';
import { BrowserRouter } from 'react-router-dom';
import App from './App';
import './index.css';

// Opt into React Router v7 behaviour flags to remove upgrade warnings.
const routerFuture = { v7_startTransition: true, v7_relativeSplatPath: true } as const;

/** Application entry point. Mounts the router and the app onto the root element. */
ReactDOM.createRoot(document.getElementById('root') as HTMLElement).render(
  <React.StrictMode>
    <BrowserRouter future={routerFuture}>
      <App />
    </BrowserRouter>
  </React.StrictMode>,
);

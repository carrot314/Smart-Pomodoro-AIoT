import React from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import App from "./App.jsx";
import { AuthProvider } from "./state/AuthContext.jsx";
import "../styles/index.css";
import "../styles/auth.css";
import "../styles/console.css";
import "../styles/devices.css";
import "../styles/history.css";
import "../styles/report.css";
import "../styles/settings.css";
import "./styles/react.css";

createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <BrowserRouter>
      <AuthProvider>
        <App />
      </AuthProvider>
    </BrowserRouter>
  </React.StrictMode>,
);

import { createRoot } from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import App from "./App.jsx";
import { AuthProvider } from "./state/AuthContext.jsx";
import { ToastProvider } from "./components/Toast.jsx";
import "../styles/index.css";
import "../styles/auth.css";
import "../styles/console.css";
import "../styles/devices.css";
import "../styles/history.css";
import "../styles/settings.css";
import "./styles/react.css";

import { initTheme } from "./utils/theme.js";

initTheme();

createRoot(document.getElementById("root")).render(
  <BrowserRouter>
    <ToastProvider>
      <AuthProvider>
        <App />
      </AuthProvider>
    </ToastProvider>
  </BrowserRouter>,
);

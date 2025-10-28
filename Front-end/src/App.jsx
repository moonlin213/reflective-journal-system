import { BrowserRouter } from "react-router"
import { Navbar } from "./components/Navbar"
import { Router } from "./router/Router"
import AuthProvider from "./contexts/AuthContext"

function App() {
  return (
      <>
        <div>
          <AuthProvider>
            <BrowserRouter>
              <Navbar />
              <Router />
            </BrowserRouter>
          </AuthProvider>
        </div>
      </>
  )
}

export default App

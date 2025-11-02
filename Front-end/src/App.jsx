import { BrowserRouter } from "react-router"
import { Navbar } from "./components/Navbar"
import { Router } from "./router/Router"
import AuthProvider from "./contexts/AuthContext"
import { DataProvider } from "./contexts/DataContext"

function App() {
  return (
      <>
        <div>
          <AuthProvider>
            <DataProvider>
              <BrowserRouter>
                <Navbar />
                <Router />
              </BrowserRouter>
            </DataProvider>
          </AuthProvider>
        </div>
      </>
  )
}

export default App

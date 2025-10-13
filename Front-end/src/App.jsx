import { BrowserRouter } from "react-router"
import { Navbar } from "./components/Navbar"
import { Router } from "./router/Router"

function App() {
  return (
      <>
        <div>
          <BrowserRouter>
            <Navbar />
            <Router />
          </BrowserRouter>
        </div>
      </>
  )
}

export default App

import { StrictMode } from "react"
import { createRoot } from "react-dom/client"
import { Provider } from "./components/ui/provider"
import "react-date-picker/dist/DatePicker.css"
import "react-calendar/dist/Calendar.css"
import "react-time-picker/dist/TimePicker.css"
import "react-clock/dist/Clock.css"
import App from "./App.jsx"

createRoot(document.getElementById("root")).render(
	<StrictMode>
		<Provider>
			<App />
		</Provider>
	</StrictMode>
)

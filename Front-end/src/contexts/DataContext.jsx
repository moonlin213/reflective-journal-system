import { createContext, useContext, useEffect, useState } from "react"
import axios from "axios"

const API_URL = import.meta.env.VITE_API_URL

const DataContext = createContext()

export const DataProvider = ({ children }) => {
	const [clinics, setClinics] = useState([])
	const [visitTypes, setVisitTypes] = useState([])
	const [pcCompetencies, setPcCompetencies] = useState([])

	const fetchData = (endpoint, setter) => {
		axios
			.get(`${API_URL}/dicts/${endpoint}`)
			.then((res) => {
				setter(res.data)
				console.log(`${endpoint} fetched:`, res.data)
			})
			.catch((err) => {
				console.error(`Failed to fetch ${endpoint}:`, err.response?.data || err.message)
			})
	}

	useEffect(() => {
		fetchData("clinics", setClinics)
		fetchData("visit_types", setVisitTypes)
		fetchData("pc_competencies", setPcCompetencies)
	}, [])

	return <DataContext.Provider value={{ clinics, visitTypes, pcCompetencies }}>{children}</DataContext.Provider>
}

export const useData = () => useContext(DataContext)

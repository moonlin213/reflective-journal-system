import { createContext, useContext, useEffect, useState } from "react"
import axios from "axios"

const API_URL = import.meta.env.VITE_API_URL

const DataContext = createContext()

export const DataProvider = ({ children }) => {
	const [clinics, setClinics] = useState([])
	const [visitTypes, setVisitTypes] = useState([])
	const [pcCompetencies, setPCCompetencies] = useState([])
	const [clCompetencies, setCLCompetencies] = useState([])
	const [pcSpecialTechniques, setPCSpecialTechniques] = useState([])
	const [pcConditions, setPCConditions] = useState([])
	const [clLensTypes, setCLLensTypes] = useState([])
	const [pcConsultationTypes, setPCConsultationTypes] = useState([])
	const [clConsultationTypes, setCLConsultationTypes] = useState([])

	const fetchData = (endpoint, setter) => {
		axios
			.get(`${API_URL}/dicts/${endpoint}`)
			.then((res) => {
				setter(res.data)
				// console.log(`Fetched ${endpoint}:`, res.data)
			})
			.catch((err) => {
				console.error(`Failed to fetch ${endpoint}:`, err.response?.data || err.message)
			})
	}

	useEffect(() => {
		fetchData("clinics", setClinics)
		fetchData("visit_types", setVisitTypes)
		fetchData("pc_competencies", setPCCompetencies)
		fetchData("cl_competencies", setCLCompetencies)
		fetchData("pc_special_techniques", setPCSpecialTechniques)
		fetchData("pc_patient_conditions", setPCConditions)
		fetchData("cl_lens_types", setCLLensTypes)
		fetchData("pc_consult_types", setPCConsultationTypes)
		fetchData("cl_types", setCLConsultationTypes)
	}, [])

	return (
		<DataContext.Provider
			value={{
				clinics,
				visitTypes,
				pcCompetencies,
				clCompetencies,
				pcSpecialTechniques,
				pcConditions,
				clLensTypes,
				pcConsultationTypes,
				clConsultationTypes,
			}}
		>
			{children}
		</DataContext.Provider>
	)
}

export const useData = () => useContext(DataContext)

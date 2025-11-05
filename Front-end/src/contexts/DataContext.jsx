import { createContext, useContext, useEffect, useState } from 'react'
import axios from 'axios'

const API_URL = import.meta.env.VITE_API_URL

const DataContext = createContext()

export const DataProvider = ({ children }) => {
	const [courses, setCourses] = useState([])
	const [consultationTypes, setConsultationTypes] = useState([])
	const [competencies, setCompetencies] = useState([])

	const [loading, setLoading] = useState(true)

	useEffect(() => {
		axios
			.get(`${API_URL}/dicts/courses`)
			.then((res) => {
				setCourses(res.data)
				console.log('Courses fetched:', res.data)
			})
			.catch((err) => {
				console.error(
					'Failed to fetch courses:',
					err.response?.data || err.message
				)
			})
	}, [])

	return (
		<DataContext.Provider value={{ courses }}>{children}</DataContext.Provider>
	)
}

export const useData = () => useContext(DataContext)

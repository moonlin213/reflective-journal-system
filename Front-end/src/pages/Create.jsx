import { useState, useEffect } from "react"
import { Heading, Field, Fieldset, Stack, HStack, Text, Flex, Spinner } from "@chakra-ui/react"
import { Tooltip } from "../components/ui/tooltip"
import DatePicker from "react-date-picker"
import TimePicker from "react-time-picker"
import axios from "axios"
import { useNavigate, useParams } from "react-router"
import { PageLayout } from "../themes/PageLayout"
import { useAuth } from "../contexts/AuthContext"
import { MyButton } from "../components/Button"
import { courseGroupLabels } from "../constants/Courses"
import { MySelect } from "../components/Select"
import { MyInputField } from "../components/InputField"
import { MyCheckbox } from "../components/Checkbox"
import { MyTextareaField } from "../components/TextareaField"
import { useData } from "../contexts/DataContext"

export default function Create({ type }) {
	const { journalId } = useParams()
	const API_URL = import.meta.env.VITE_API_URL
	const { token } = useAuth()

	const {
		clinics,
		pcCompetencies,
		clCompetencies,
		pcSpecialTechniques,
		pcConditions,
		clLensTypes,
		pcConsultationTypes,
		clConsultationTypes,
	} = useData()

	const [course, setCourse] = useState(courseGroupLabels.primaryCare)

	const [consultationDate, setConsultationDate] = useState(new Date())
	const [consultationTime, setConsultationTime] = useState("09:00")

	const [patientID, setPatientID] = useState("")
	const [patientInitials, setPatientInitials] = useState("")
	const [patientAge, setPatientAge] = useState("")

	const [pcType, setPCType] = useState(null)
	const [otherPCText, setOtherPCText] = useState("")
	const [clType, setCLType] = useState(null)
	const [otherCLText, setOtherCLText] = useState("")

	const [selectedPCCompetencies, setSelectedPCCompetencies] = useState([])
	const [selectedCLCompetencies, setSelectedCLCompetencies] = useState([])

	const [selectedTechniques, setSelectedTechniques] = useState([])
	const [selectedConditions, setSelectedConditions] = useState([])
	const [selectedLensTypes, setSelectedLensTypes] = useState([])
	const [selectedClinic, setSelectedClinic] = useState(null)
	const [selectedClinicOtherText, setSelectedClinicOtherText] = useState("")

	const [caseSummary, setCaseSummary] = useState("")
	const [strengths, setStrengths] = useState("")
	const [improvements, setImprovements] = useState("")

	const [aiQuestions, setAIQuestions] = useState([])
	const [isAILoading, setIsAILoading] = useState(false)
	const [aiQA, setAIQA] = useState([])

	const [journalID, setJournalID] = useState("")

	const navigate = useNavigate()

	const createJournalData = () => {
		return {
			course_code: course,
			clinic_id: selectedClinic,
			visit_type_id: 1,
			clinic_other_text: selectedClinicOtherText,
			visit_other_text: "",
			consultation_date: consultationDate.toISOString().split("T")[0],
			consultation_time: consultationTime,
			patient_initials: patientInitials,
			patient_local_id: patientID,
			patient_age_years: Number(patientAge),
			case: {
				summary: caseSummary,
				concluding_comments: "",
			},
			self_eval: {
				good: strengths,
				improve: improvements,
			},
			extras: {
				cl_type_id: clType,
				cl_type_other_text: otherCLText,
				pc_consult_type_id: pcType,
				pc_consult_type_other_text: otherPCText,
				pc_competency_unsat_ids: selectedPCCompetencies,
				cl_competency_unsat_ids: selectedCLCompetencies,
				pc_special_technique_ids: selectedTechniques,
				pc_patient_condition_ids: selectedConditions,
				cl_lens_types_ids: selectedLensTypes,
				pc_special_techniques_ids: selectedTechniques,
				pc_patient_conditions_ids: selectedConditions,
			},
			custom_qas: aiQA,
		}
	}

	const handleSelectPCType = (value) => {
		const numericValue = Number(value)
		setPCType(numericValue)
		if (numericValue !== pcConsultationTypes.length) {
			setOtherPCText("")
		}
	}

	const handleSelectCLType = (value) => {
		const numericValue = Number(value)
		setCLType(numericValue)
		if (numericValue !== clConsultationTypes.length) {
			setOtherCLText("")
		}
	}

	const handleSelectClinic = (value) => {
		const numericValue = Number(value)
		setSelectedClinic(numericValue)
		if (numericValue !== clinics.length) {
			setSelectedClinicOtherText("")
		}
	}

	const handleAddQA = (question, answer, order) => {
		setAIQA((prevAIQA) => {
			const existingQAIndex = prevAIQA.findIndex((item) => item.question === question)

			const newQA = {
				question: question,
				answer: answer,
				order: order, // Use the order parameter
				section_code: "AI_REFLECTION", // Add a default section_code
			}

			if (existingQAIndex > -1) {
				// If question exists, update the item
				const updatedQA = [...prevAIQA]
				updatedQA[existingQAIndex] = newQA
				return updatedQA
			} else {
				// If question doesn't exist, add the new object
				return [...prevAIQA, newQA]
			}
		})
	}

	const handleSaveDraft = async () => {
		const newJournal = createJournalData()
		return await axios.post(`${API_URL}/journals`, newJournal, {
			headers: {
				Authorization: `Bearer ${token}`,
				"Content-Type": "application/json",
			},
		})
	}

	const handleEditDraft = async (id) => {
		const updatedJournal = createJournalData()
		console.log("Updated Journal Data:", updatedJournal)
		return await axios.put(`${API_URL}/journals/${id}`, updatedJournal, {
			headers: {
				Authorization: `Bearer ${token}`,
				"Content-Type": "application/json",
			},
		})
	}

	const handleSubmit = (id) => {
		axios
			.post(
				`${API_URL}/journals/${id}/submit`,
				{},
				{
					headers: {
						Authorization: `Bearer ${token}`,
						"Content-Type": "application/json",
					},
				}
			)
			.then((res) => {
				alert("Journal submitted successfully!")
			})
			.catch((err) => console.error(err))
	}

	const fetchAIQuestions = async (id) => {
		return await axios.post(
			`${API_URL}/journals/${id}/generate_question`,
			{},
			{
				headers: {
					Authorization: `Bearer ${token}`,
					"Content-Type": "application/json",
				},
			}
		)
	}

	const handleAIPrompts = async () => {
		setIsAILoading(true)
		try {
			const res = await handleSaveDraft()
			setJournalID(res.data.id)
			await fetchAIQuestions(res.data.id).then((response) => {
				setAIQuestions(response.data.ai_questions)
			})
		} catch (err) {
			console.error(err)
		} finally {
			setIsAILoading(false)
		}
	}

	const handleSaveAndSubmit = async () => {
		try {
			await handleEditDraft(journalID)
			handleSubmit(journalID)
			navigate(`/details/${journalID}`)
		} catch (err) {
			console.error(err)
		}
	}

	const handleSaveButton = async () => {
		try {
			const res = await handleEditDraft(journalID)
			console.log(res)
			alert("Form saved!")
			navigate(`/details/${journalID}`)
		} catch (err) {
			return console.error(err)
		}
	}

	const loadJournal = async () => {
		axios
			.get(`${API_URL}/journals/${journalId}`, {headers: {'Authorization': `Bearer ${localStorage.getItem('token')}`}})
			.then((res) => {
				console.log("Journal details:", res.data)
				setCourse(res.data.course_code);
				setSelectedClinic(res.data.clinic_id);
				setSelectedClinicOtherText(res.data.clinic_other_text);
				setConsultationDate(new Date(res.data.consultation_date.replace("-", "/")));
				setConsultationTime(res.data.consultation_time);
				setPatientInitials(res.data.patient_initials);
				setPatientID(res.data.patient_local_id);
				setPatientAge(res.data.patient_age_years);
				setCaseSummary(res.data.case_summary);
				setStrengths(res.data.self_eval_good);
				setImprovements(res.data.self_eval_improve);
				setCLType(res.data.cl_type_id);
				setOtherCLText(res.data.cl_type_other_text);
				setPCType(res.data.pc_consult_type_id);
				setOtherCLText(res.data.pc_consult_type_other_text);
				setSelectedPCCompetencies((res.data.pc_competencies_unsat || []).map(i => i.id));
				setSelectedCLCompetencies((res.data.cl_competencies_unsat || []).map(i => i.id));
				setSelectedTechniques((res.data.pc_special_techniques || []).map(i => i.id));
				setSelectedConditions((res.data.pc_patient_conditions || []).map(i => i.id));
				setSelectedLensTypes((res.data.cl_lens_types || []).map(i => i.id));
				// Here you would set the state with the fetched journal details
				setAIQA(res.data.custom_qas || []);
				setAIQuestions(res.data.custom_qas?.map(qa => qa.question) || []);
			})
			.catch((error) => {
				console.error("Error fetching journal details:", error)
			})
	}

	useEffect(() => {
		if (type === 'edit') {
			loadJournal();
		}
		return
	}, [])

	return (
		<PageLayout>
			<Heading color="gray.950" size="3xl">
				{type === 'edit'?'Edit':'Create'} Your Journal
			</Heading>
			<HStack spacing={4}>
				<MyButton
					variant={course === courseGroupLabels.primaryCare ? "solid" : "outline"}
					onClick={() => setCourse(courseGroupLabels.primaryCare)}
				>
					{courseGroupLabels.primaryCare}
				</MyButton>
				<MyButton
					variant={course === courseGroupLabels.contactLens ? "solid" : "outline"}
					onClick={() => setCourse(courseGroupLabels.contactLens)}
				>
					{courseGroupLabels.contactLens}
				</MyButton>
			</HStack>
			<Field.Root my={2} colorPalette="gray.950">
				<HStack>
					<Field.Label color="gray.950" fontSize="lg">
						Consultation Date and Time
					</Field.Label>
					<DatePicker onChange={setConsultationDate} value={consultationDate} format="dd-MM-yyyy" clearIcon={null} />
					<TimePicker
						onChange={(value) => {
							setConsultationTime(value)
						}}
						value={consultationTime}
						clearIcon={null}
						disableClock={true}
						openClockOnFocus={true}
						shouldOpenClock={({ reason }) => reason === "focus"}
					/>
				</HStack>
				<Field.HelperText color="gray.950" fontSize="sm">
					Select the date time of your consultation.
				</Field.HelperText>
			</Field.Root>
			<Fieldset.Root size="xl">
				<Stack>
					<Fieldset.Legend fontSize="xl">Patient Information</Fieldset.Legend>
					<Fieldset.HelperText color="gray.950">Please provide the following patient details.</Fieldset.HelperText>
				</Stack>
				<Fieldset.Content>
					<HStack>
						<MyInputField
							label="Patient ID"
							placeholder="Enter patient ID"
							value={patientID}
							onChange={(e) => setPatientID(e.target.value)}
						/>
						<MyInputField
							label="Patient Initials"
							placeholder="Enter patient initials"
							value={patientInitials}
							onChange={(e) => setPatientInitials(e.target.value)}
						/>
						<MyInputField
							label="Patient Age"
							placeholder="Enter patient age"
							value={patientAge}
							onChange={(e) => setPatientAge(e.target.value)}
						/>
					</HStack>
				</Fieldset.Content>
			</Fieldset.Root>

			{course === courseGroupLabels.primaryCare && (
				<>
					<Field.Root my={2} colorPalette="gray.950">
						<Flex w="45%">
							<Field.Label color="gray.950" fontSize="lg" whiteSpace="nowrap" mr={2}>
								Consulation Type
							</Field.Label>
							<MySelect
								options={pcConsultationTypes}
								value={pcType}
								onChange={handleSelectPCType}
								useKeyValuePairs={true}
								placeholder="Select consultation type"
							/>
						</Flex>
					</Field.Root>
					{pcType === pcConsultationTypes.length && (
						<MyInputField
							label="Please specify"
							placeholder="Specify other consultation type"
							value={otherPCText}
							onChange={(e) => setOtherPCText(e.target.value)}
						/>
					)}

					<Text fontSize="xl">Competency Student Self-Assessment, Tick (✓) all boxes you considerd Unsatisfactory</Text>
					<MyCheckbox
						options={pcCompetencies}
						selected={selectedPCCompetencies}
						setSelected={setSelectedPCCompetencies}
						column={5}
					/>
					<Text fontSize="xl">Special Technique conducted</Text>
					<MyCheckbox
						options={pcSpecialTechniques}
						selected={selectedTechniques}
						setSelected={setSelectedTechniques}
						column={4}
					/>
					<Text fontSize="xl">Condition in the patient seen</Text>
					<MyCheckbox
						options={pcConditions}
						selected={selectedConditions}
						setSelected={setSelectedConditions}
						column={3}
					/>
				</>
			)}
			{course === courseGroupLabels.contactLens && (
				<>
					<Field.Root my={2} colorPalette="gray.950">
						<Flex w="45%">
							<Field.Label color="gray.950" fontSize="lg" whiteSpace="nowrap" mr={2}>
								Consulation Type
							</Field.Label>
							<MySelect
								options={clConsultationTypes}
								value={clType}
								onChange={handleSelectCLType}
								useKeyValuePairs={true}
								placeholder="Select consultation type"
							/>
						</Flex>
					</Field.Root>
					{clType === clConsultationTypes.length && (
						<MyInputField
							label="Please specify"
							placeholder="Specify other consultation type"
							value={otherCLText}
							onChange={(e) => setOtherCLText(e.target.value)}
						/>
					)}
					<Field.Root my={2} colorPalette="gray.950">
						<Flex w="45%">
							<Field.Label color="gray.950" fontSize="lg" whiteSpace="nowrap" mr={2}>
								Select Clinic
							</Field.Label>
							<MySelect
								options={clinics}
								value={selectedClinic}
								onChange={handleSelectClinic}
								useKeyValuePairs={true}
								placeholder="Select consultation clinic"
							/>
						</Flex>
					</Field.Root>
					{selectedClinic === clinics.length && (
						<MyInputField
							label="Please specify"
							placeholder="Specify other consultation clinic"
							value={selectedClinicOtherText}
							onChange={(e) => setSelectedClinicOtherText(e.target.value)}
						/>
					)}
					<Text fontSize="xl">Competency Student Self-Assessment, Tick (✓) all boxes you considerd Unsatisfactory</Text>
					<MyCheckbox
						options={clCompetencies}
						selected={selectedCLCompetencies}
						setSelected={setSelectedCLCompetencies}
						column={2}
					/>
					<Text fontSize="xl">Types of Contact Lenses used</Text>
					<MyCheckbox
						options={clLensTypes}
						selected={selectedLensTypes}
						setSelected={setSelectedLensTypes}
						column={3}
					/>
				</>
			)}
			<MyTextareaField
				label="Case Summary"
				helperText="Must include case analysis, and patient management"
				placeholder="Click here to enter text"
				onChange={(value) => setCaseSummary(value)}
				value={caseSummary}
			/>
			<MyTextareaField
				label="What I did well"
				placeholder="Click here to enter text"
				onChange={(value) => setStrengths(value)}
				value={strengths}
			/>
			<MyTextareaField
				label="What I could improve on"
				placeholder="Click here to enter text"
				onChange={(value) => setImprovements(value)}
				value={improvements}
			/>
			<Field.Root my={2} colorPalette="gray.950">
				<Field.Label color="gray.950" fontSize="xl">
					AI Generation
				</Field.Label>
				{isAILoading ? (
					<Flex align="center" gap={2}>
						<Spinner />
						<Text>AI question is generating, please wait for few seconds...</Text>
						<Spinner />
					</Flex>
				) : (
					(type !== "edit" || aiQA.length === 0) && (
						<MyButton variant="outline" onClick={handleAIPrompts}>
							Generate AI prompts
						</MyButton>
					)
					// <MyButton variant="outline" onClick={handleAIPrompts}>
					// 	Generate AI prompts
					// </MyButton>
				)}
			</Field.Root>
			{aiQuestions.length > 0 &&
				aiQuestions.map((prompt, index) => {
					const matched = aiQA.find((qa) => qa.question === prompt);
					return(
						<MyTextareaField
							key={index}
							label={`AI Question ${index + 1}: ${prompt}`}
							placeholder="Click here to enter text"
							value={matched?.answer || ""}
							onChange={(value) => handleAddQA(prompt, value, index)}
							helperText={"Question generated by AI to help you reflect on your consultation."}
						/>
					);
				})}
			<Flex justify="flex-end" gap={2}>
				<HStack spacing={4}></HStack>
				<Tooltip
					content="Please generate AI prompts first to enable saving."
					showArrow
					disabled={aiQuestions.length > 0}
				>
					<MyButton variant="surface" onClick={handleSaveButton} disabled={aiQuestions?.length === 0}>
						Save
					</MyButton>
				</Tooltip>
				<Tooltip
					content="Please generate AI prompts first to enable submitting."
					showArrow
					disabled={aiQuestions.length > 0}
				>
					<MyButton onClick={handleSaveAndSubmit} disabled={aiQuestions?.length === 0}>
						Submit Journal
					</MyButton>
				</Tooltip>
			</Flex>
		</PageLayout>
	)
}

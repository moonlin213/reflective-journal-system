import { useState, useEffect } from "react"
import { Heading, Field, Fieldset, Stack, HStack, Text, Flex, StackSeparator } from "@chakra-ui/react"
import DatePicker from "react-date-picker"
import TimePicker from "react-time-picker"
import { v4 } from "uuid"
import axios from "axios"
import { useNavigate } from "react-router"
import { PageLayout } from "../themes/PageLayout"
import { MyButton } from "../components/Button"
import { courseGroupLabels } from "../constants/Courses"
import { MySelect } from "../components/Select"
import { MyInputField } from "../components/InputField"
import { pcConsultationTypes, clConsultationTypes } from "../constants/ConsultationTypes"
import { MyCheckbox } from "../components/Checkbox"
import { MyTextareaField } from "../components/TextareaField"
import { pcCompetencies, clCompetencies } from "../constants/Competencies"
import { specialTechniques } from "../constants/SpecialTechniques"
import {
	RefractiveErrors,
	BinocularVisionAnomalies,
	AnteriorSegmentDiseases,
	PosteriorSegmentDiseases,
	NoneCondition,
} from "../constants/Conditions"
import { contactLensesTypes } from "../constants/ContactLensesTypes"

export default function Create() {
	const API_URL = import.meta.env.VITE_API_URL
	const token = localStorage.getItem("token")
	const [course, setCourse] = useState(courseGroupLabels.primaryCare)

	const [consultationDate, setConsultationDate] = useState(new Date())
	const [consultationTime, setConsultationTime] = useState("09:00")

	const [patientID, setPatientID] = useState("")
	const [patientInitials, setPatientInitials] = useState("")
	const [patientAge, setPatientAge] = useState("")

	const [pcType, setPCType] = useState("0")
	const [otherPCText, setOtherPCText] = useState("")
	const [clType, setCLType] = useState("0")
	const [otherCLText, setOtherCLText] = useState("")

	const [selectedPCCompetencies, setSelectedPCCompetencies] = useState([])
	const [selectedCLCompetencies, setSelectedCLCompetencies] = useState([])

	const [selectedTechniques, setSelectedTechniques] = useState([])
	const [selectedConditions, setSelectedConditions] = useState([])
	const [selectedCLTypes, setSelectedCLTypes] = useState([])

	const [caseSummary, setCaseSummary] = useState("")
	const [strengths, setStrengths] = useState("")
	const [improvements, setImprovements] = useState("")

	const [consultationID, setConsultationID] = useState(null)

	const navigate = useNavigate()

	const handleSelectPCType = (value) => {
		setPCType(value)
		if (value !== "4") {
			setOtherPCText("")
		}
	}

	const handleSelectCLType = (value) => {
		setCLType(value)
		if (value !== "4") {
			setOtherCLText("")
		}
	}

	const handleSubmit = () => {
		const trimmedCourse = course.includes("/") ? course.split("/")[0] : course
		const newJournal = {
			course_code: trimmedCourse,
			consultation_id: consultationID,
			consultation: {
				course_code: trimmedCourse,
				clinic_id: 1,
				visit_type_id: 1,
				clinic_other_text: "",
				visit_other_text: "",
				consultation_date: consultationDate.toISOString().split("T")[0],
				consultation_time: consultationTime,
				patient_initials: patientInitials,
				patient_local_id: patientID,
				patient_age_years: Number(patientAge),
			},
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
				cl_main_indication_id: 0,
				cl_indication_other_text: "",
				skills_top5_ids: [0, 0, 0, 0, 0],
				skills_other_text: "",
				pc_consult_type_id: pcType,
				pc_consult_type_other_text: otherPCText,
				pc_competency_unsat_ids: selectedPCCompetencies,
			},
			custom_qas: [],
		}
		axios
			.post(`${API_URL}/journals`, newJournal, {
				headers: {
					Authorization: `Bearer ${token}`,
					"Content-Type": "application/json",
				},
			})
			.then((res) => console.log(res))

		alert("Form submitted!")
		// navigate(`/details/${journalId}`)
	}

	useEffect(() => {
		const consultationUUID = v4()
		console.log("Generated Consultation UUID:", consultationUUID)
	}, [])

	return (
		<PageLayout>
			<Heading color="gray.950" size="3xl">
				Create Your Journal
			</Heading>
			<HStack spacing={4}>
				<MyButton
					variant={course === "OPTM8522/8512" ? "solid" : "outline"}
					onClick={() => setCourse(courseGroupLabels.primaryCare)}
				>
					{courseGroupLabels.primaryCare}
				</MyButton>
				<MyButton
					variant={course === "OPTM8521" ? "solid" : "outline"}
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

			{course === "OPTM8522/8512" && (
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
					<Text>Special Technique conducted</Text>
					<MyCheckbox
						options={specialTechniques}
						selected={selectedTechniques}
						setSelected={setSelectedTechniques}
						column={4}
					/>
					<Text>Condition in the patient seen</Text>
					{[
						RefractiveErrors,
						BinocularVisionAnomalies,
						AnteriorSegmentDiseases,
						PosteriorSegmentDiseases,
						NoneCondition,
					].map((group) => (
						<Stack separator={StackSeparator}>
							<MyCheckbox
								options={group}
								selected={selectedConditions}
								setSelected={setSelectedConditions}
								column={3}
							/>
						</Stack>
					))}
					<Text>Selected IDs: {JSON.stringify(selectedConditions)}</Text>
				</>
			)}
			{course === "OPTM8521" && (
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
					<Text fontSize="xl">
						Competency Student Self-Assessment, Cross (X) all boxes you considerd Unsatisfactory
					</Text>
					<MyCheckbox
						options={clCompetencies}
						selected={selectedCLCompetencies}
						setSelected={setSelectedCLCompetencies}
						column={2}
					/>
					<Text>Selected IDs: {JSON.stringify(selectedCLCompetencies)}</Text>
					<Text>Types of Contact Lenses used</Text>
					<MyCheckbox
						options={contactLensesTypes}
						selected={selectedCLTypes}
						setSelected={setSelectedCLTypes}
						column={3}
					/>
				</>
			)}
			<MyTextareaField
				label="Case Summary"
				helperText="Must include case analysis, and patient management"
				placeholder="Click here to enter text"
				onChange={(value) => setCaseSummary(value)}
			/>
			<MyTextareaField
				label="What I did well"
				placeholder="Click here to enter text"
				onChange={(value) => setStrengths(value)}
			/>
			<MyTextareaField
				label="What I could improve on"
				placeholder="Click here to enter text"
				onChange={(value) => setImprovements(value)}
			/>
			<Field.Root my={2} colorPalette="gray.950">
				<Field.Label color="gray.950">AI Generation</Field.Label>
				<MyButton variant="outline">Generate AI prompts</MyButton>
			</Field.Root>
			<Field.Root my={2} colorPalette="gray.950">
				<Field.Label color="gray.950">Supervisor Feedback</Field.Label>
				<Text textStlye="sm">Supervisor: </Text>
				<Text textStyle="sm">Feedback will be provided by your supervisor after submission.</Text>
			</Field.Root>
			<Flex justify="flex-end" gap={2}>
				<HStack spacing={4}></HStack>
				<MyButton variant="surface">Save</MyButton>
				<MyButton onClick={handleSubmit}>Submit Journal</MyButton>
			</Flex>
		</PageLayout>
	)
}

import { useState, useEffect } from "react"
import { Heading, Field, Fieldset, Stack, HStack, Text, Flex, StackSeparator } from "@chakra-ui/react"
import DatePicker from "react-date-picker"
import TimePicker from "react-time-picker"
import axios from "axios"
import { useNavigate, useParams } from "react-router"
import { PageLayout } from "../themes/PageLayout"
import { MyButton } from "../components/Button"
import { courseGroupLabels } from "../constants/Courses"
import { MySelect } from "../components/Select"
import { MyInputField } from "../components/InputField"
import { MyCheckbox } from "../components/Checkbox"
import { MyTextareaField } from "../components/TextareaField"
import { useData } from "../contexts/DataContext"

export default function Edit() {
	const { journalId } = useParams()
	const API_URL = import.meta.env.VITE_API_URL
	const token = localStorage.getItem("token")

	const {
		clinics,
		visitTypes,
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

	const [aiPrompts, setAIPrompts] = useState([])

	const navigate = useNavigate()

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

	const handleAIPrompts = () => {
		/*     axios
      .post(`${API_URL}/ai/generate-prompts`, {
        case_summary: caseSummary,
        strengths: strengths,
        improvements: improvements,
      }, {
        headers: {
          Authorization: `Bearer ${token}`,
          "Content-Type": "application/json",
        },
      })
      .then((res) => {
        setAIPrompts(res.data.prompts)
      })
      .catch((err) => console.error(err)) */
		const generatedPrompts = [
			"Consider discussing the patient's lifestyle and how it may impact their eye health.",
			"Reflect on the communication techniques used during the consultation.",
			"Evaluate the effectiveness of the treatment plan proposed.",
		]
		setAIPrompts(generatedPrompts)
	}

	const handleSave = () => {
		const newJournal = {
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
				cl_lens_type_ids: selectedLensTypes,
			},
			custom_qas: [],
		}
		axios
			.put(`${API_URL}/journals/${journalId}`, newJournal, {
				headers: {
					Authorization: `Bearer ${token}`,
					"Content-Type": "application/json",
				},
			})
			.then((res) => {
				console.log(res.data), alert("Form submitted!"), navigate(`/details/${res.data.id}`)
			})
			.catch((err) => console.error(err))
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
				setSelectedCLCompetencies(res.data.cl_competencies_unsat || []);
				setSelectedTechniques(res.data.pc_special_techniques || []);
				setSelectedConditions(res.data.pc_patient_conditions || []);
				setSelectedLensTypes(res.data.cl_lens_types || []);
				// Here you would set the state with the fetched journal details
			})
			.catch((error) => {
				console.error("Error fetching journal details:", error)
			})
	}

	useEffect(() => {
		loadJournal();
		return
	}, [])

	return (
		<PageLayout>
			<Heading color="gray.950" size="3xl">
				Edit Your Journal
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
					<Text fontSize="xl">
						Competency Student Self-Assessment, Cross (X) all boxes you considerd Unsatisfactory
					</Text>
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
				value={caseSummary}
				onChange={(value) => setCaseSummary(value)}
			/>
			<MyTextareaField
				label="What I did well"
				placeholder="Click here to enter text"
				value={strengths}
				onChange={(value) => setStrengths(value)}
			/>
			<MyTextareaField
				label="What I could improve on"
				placeholder="Click here to enter text"
				value={improvements}
				onChange={(value) => setImprovements(value)}
			/>
			<Field.Root my={2} colorPalette="gray.950">
				<Field.Label color="gray.950" fontSize="xl">
					AI Generation
				</Field.Label>
				<MyButton variant="outline" onClick={handleAIPrompts}>
					Generate AI prompts
				</MyButton>
			</Field.Root>
			{aiPrompts.length > 0 &&
				aiPrompts.map((prompt, index) => (
					<MyTextareaField
						key={index}
						label={`AI Prompt ${index + 1}: ${prompt}`}
						placeholder="Click here to enter text"
						onChange={() => {}}
						helperText={"Question generated by AI to help you reflect on your consultation."}
					/>
				))}
			<Field.Root my={2} colorPalette="gray.950">
				<Field.Label color="gray.950" fontSize="xl">
					Supervisor Feedback
				</Field.Label>
				<Text textStlye="sm">Supervisor: </Text>
				<Text textStyle="sm">Feedback will be provided by your supervisor after submission.</Text>
			</Field.Root>
			<Flex justify="flex-end" gap={2}>
				<HStack spacing={4}></HStack>
				<MyButton variant="surface" onClick={handleSave}>
					Save
				</MyButton>
				<MyButton>Submit Journal</MyButton>
			</Flex>
		</PageLayout>
	)
}

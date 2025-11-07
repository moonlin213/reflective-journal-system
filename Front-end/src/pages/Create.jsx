import { useState, useEffect } from "react"
import { Heading, Field, Fieldset, Stack, HStack, Text, Flex } from "@chakra-ui/react"
import DatePicker from "react-date-picker"
import TimePicker from "react-time-picker"
import { useNavigate } from "react-router"
import { PageLayout } from "../themes/PageLayout"
import { MyButton } from "../components/Button"
import { useData } from "../contexts/DataContext"
import { courseGroupLabels } from "../constants/Courses"
import { MySelect } from "../components/Select"
import { MyInputField } from "../components/InputField"
import { consultationTypesPC, consultationTypesCL } from "../constants/ConsultationTypes"
import { MyCheckboxGroup } from "../components/Checkbox"
import { MyTextareaField } from "../components/TextareaField"

export default function Create() {
	const [course, setCourse] = useState(courseGroupLabels.primaryCare)

	const { pcCompetencies } = useData()

	const [date, setDate] = useState(new Date())
	const [time, setTime] = useState("09:00")

	const [patientID, setPatientID] = useState("")
	const [patientInitials, setPatientInitials] = useState("")
	const [patientAge, setPatientAge] = useState("")

	const [pcType, setPCType] = useState("")
	const [otherPCText, setOtherPCText] = useState("")
	const [clType, setCLType] = useState("")
	const [otherCLText, setOtherCLText] = useState("")

	const [pcCompetenciesSelected, setPCCompetenciesSelected] = useState([])
	const [clCompetenciesSelected, setCLCompetenciesSelected] = useState([])

	const [caseSummary, setCaseSummary] = useState("")
	const [strengths, setStrengths] = useState("")
	const [improvements, setImprovements] = useState("")

	const [consultationID, setConsultationID] = useState(null)

	const navigate = useNavigate()

	const handleConsultationID = () => {
		const [hours, minutes] = time.split(":").map(Number)

		const combinedDateTime = new Date(date)
		combinedDateTime.setHours(hours)
		combinedDateTime.setMinutes(minutes)
		combinedDateTime.setSeconds(0)
		combinedDateTime.setMilliseconds(0)

		const newConsultationID = combinedDateTime.getTime()
		setConsultationID(newConsultationID)

		console.log("Generated Consultation ID:", consultationID)
	}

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
		/* 		const newJournal = {
			course,
			date,
			time,
			patientID,
			patientInitials,
			patientAge,
			consultationID,
			pcType: pcType === "4" ? otherPCText : pcType,
			clType: clType === "4" ? otherCLText : clType,
			pcCompetenciesSelected,
			clCompetenciesSelected,
			caseSummary,
			strengths,
			improvements,
		}
		localStorage.setItem("journalData", JSON.stringify(newJournal))
		console.log("Submitting Journal:", newJournal) */
		alert("Form submitted!")
		navigate("/details")
	}

	useEffect(() => {
		return
	}, [course])

	return (
		<PageLayout>
			<Heading color="gray.950" size="3xl">
				Create Your Journal
			</Heading>
			<HStack spacing={4}>
				<MyButton
					variant={course === "OPTM8512/8522" ? "solid" : "outline"}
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
					<DatePicker onChange={setDate} value={date} format="dd-MM-yyyy" clearIcon={null} />
					<TimePicker
						onChange={(value) => {
							setTime(value)
							handleConsultationID()
						}}
						value={time}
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

			{course === "OPTM8512/8522" && (
				<>
					<Field.Root my={2} colorPalette="gray.950">
						<Flex w="45%">
							<Field.Label color="gray.950" fontSize="lg" whiteSpace="nowrap" mr={2}>
								Consulation Type
							</Field.Label>
							<MySelect
								options={consultationTypesPC}
								value={pcType}
								onChange={handleSelectPCType}
								useKeyValuePairs={true}
								placeholder="Select consultation type"
							/>
						</Flex>
					</Field.Root>
					{pcType === consultationTypesPC.length - 1 && (
						<MyInputField
							label="Please specify"
							placeholder="Specify other consultation type"
							value={otherPCText}
							onChange={(e) => setOtherPCText(e.target.value)}
						/>
					)}

					<Text fontSize="xl">
						Competency Student Self-Assessment, Cross (X) all boxes you considerd Unsatisfactory
					</Text>
					<MyCheckboxGroup
						options={pcCompetencies}
						checkedValues={pcCompetenciesSelected}
						onChange={(value) => {
							setPCCompetenciesSelected(value)
							console.log(value)
						}}
						column={5}
					/>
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
								options={consultationTypesCL}
								value={clType}
								onChange={handleSelectCLType}
								useKeyValuePairs={true}
								placeholder="Select consultation type"
							/>
						</Flex>
					</Field.Root>
					{clType === consultationTypesCL.length - 1 && (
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
					<MyCheckboxGroup
						options={pcCompetencies}
						checkedValues={clCompetenciesSelected}
						onChange={setCLCompetenciesSelected}
						column={5}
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
				<MyButton onClick={handleSubmit}>Submit Journal</MyButton>
			</Flex>
		</PageLayout>
	)
}
